# 6. Padrões GoF

O projeto aplica três padrões comportamentais do catálogo Refactoring Guru.
As páginas abaixo mostram o problema concreto, o código, o diagrama de classes,
os benefícios e os custos de cada padrão.

| Padrão | Problema tratado | Documentação e situação |
| --- | --- | --- |
| Strategy | Selecionar a fórmula de frete pela modalidade | [Cálculo de frete](padroes/strategy.md), implementado no [PR #2](https://github.com/DuhFr3itas/rota-pedidos/pull/2) |
| State | Definir as ações permitidas em cada estado do pedido | [Ciclo de vida dos pedidos](padroes/state.md), implementado no [PR #4](https://github.com/DuhFr3itas/rota-pedidos/pull/4) |
| Observer | Distribuir eventos para auditoria e notificações internas | [Auditoria e notificações](padroes/observer.md), implementado no [PR #4](https://github.com/DuhFr3itas/rota-pedidos/pull/4) |

Os três participam do fluxo transacional do serviço de pedidos, integrado no
[PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5): o frete é calculado antes da
reserva; os observadores registram os efeitos antes do commit; uma mudança de estado
pode solicitar a devolução do estoque.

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

<!-- evidencia:app/application/service.py:OrderService.change -->
[app/application/service.py:45–53](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/service.py#L45-L53)

```python
    def change(self, order_id: int, action: str) -> Order:
        with self.unit_of_work.transaction():
            order = self.orders.get(order_id)
            transition = self.lifecycle.transition(order.status, action)
            if transition.restore_stock:
                self.inventory.restore(order.sku, order.quantity)
            updated = self.orders.update_status(order_id, transition.status)
            self.events.publish(OrderEvent(updated.id, updated.status))
        return updated
```
<!-- /evidencia -->
