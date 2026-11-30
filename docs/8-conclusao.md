# 8. Conclusão

A implementação reúne reserva de estoque, cálculo de frete, estados de pedido e histórico em um fluxo transacional. Os 24 testes automatizados passaram na revisão local de 30/11/2026, com Python 3.14.7, incluindo falhas e rollback. Também foram verificados os comandos de estoque, criação, despacho, entrega, histórico e saúde do banco, usando SQLite em memória.

O desenho em camadas torna as regras de domínio acessíveis sem depender do SQLite, e Strategy, State e Observer resolvem os problemas detalhados na [documentação dos padrões](6-gof.md). Por outro lado, a quantidade de classes aumenta; os observadores síncronos podem prolongar a transação e SQLite limita gravações concorrentes, conforme os [trade-offs de qualidade](2-qualidade.md).


Em uma evolução, seria útil adicionar pedidos com múltiplos itens, autenticação, testes concorrentes, medição de latência e uma interface web. Se o volume exigisse múltiplos escritores, reavaliaríamos o banco; se houvesse comunicação externa, estudaríamos outbox e entrega idempotente.

## Evidência do fluxo central

<!-- evidencia:app/application/service.py:OrderService.create -->
[app/application/service.py:35–43](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/service.py#L35-L43)

```python
    def create(self, request: CreateOrder) -> Order:
        if not request.sku.strip():
            raise BusinessError("SKU obrigatório.")
        freight = self.shipping.quote(request.mode, request.quantity, request.distance_km)
        with self.unit_of_work.transaction():
            self.inventory.reserve(request.sku, request.quantity)
            order = self.orders.create(request.sku, request.quantity, request.mode, freight)
            self.events.publish(OrderEvent(order.id, order.status))
        return order
```
<!-- /evidencia -->

<!-- evidencia:tests/test_orders.py:OrderTests.test_observer_failure_rolls_back -->
[tests/test_orders.py:68–79](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/tests/test_orders.py#L68-L79)

```python
    def test_observer_failure_rolls_back(self):
        self.service.events.subscribe(FailingObserver())
        with self.assertRaises(RuntimeError):
            self.create()
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)
        self.assertEqual(self.store.list_orders(), [])
        self.assertEqual(
            self.store.connection.execute("SELECT COUNT(*) FROM audit").fetchone()[0], 0
        )
        self.assertEqual(
            self.store.connection.execute("SELECT COUNT(*) FROM notifications").fetchone()[0], 0
        )
```
<!-- /evidencia -->

## Referências

- ISO/IEC. *ISO/IEC 25010:2023 — Product quality model*. 2023. https://www.iso.org/standard/78176.html
- SHVETS, Alexander / Refactoring Guru. *Padrões de Projeto*. s.d. https://refactoring.guru/pt-br/design-patterns
- SHVETS, Alexander / Refactoring Guru. *Code Smells*. s.d. https://refactoring.guru/refactoring/smells
- Python Software Foundation. *Python 3.11 Documentation: sqlite3 e unittest*. 2022, documentação mantida. https://docs.python.org/3.11/library/sqlite3.html e https://docs.python.org/3.11/library/unittest.html
- Astral. *Ruff documentation*. s.d. https://docs.astral.sh/ruff/
- BROWN, Simon. *The C4 model for visualising software architecture*. s.d. https://c4model.com/
