# ADR-0001 — Adotar monolito em camadas

**Status:** Aceito; implementação incorporada à `main` nos PRs abaixo.

## Contexto
Uma operação local exige regras de estoque e pedido consistentes sem infraestrutura distribuída.

## Decisão
Um processo Python CLI com módulos internos e um arquivo SQLite.

## Alternativas consideradas e descartadas
Microsserviços: coordenação e implantação desnecessárias. Eventos distribuídos: broker e consistência eventual sem necessidade.

## Consequências positivas
Execução simples e chamadas locais.

## Consequências negativas
Escala e implantação não independentes.

## PR de implementação
<!-- pr:0001 -->[PR #2](https://github.com/DuhFr3itas/rota-pedidos/pull/2) — base de domínio e contratos; [PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5) — composição e integração do monolito em um processo CLI.<!-- /pr -->

Registro original da decisão: [PR #3](https://github.com/DuhFr3itas/rota-pedidos/pull/3). Os links acima identificam os PRs que implementaram a decisão.

## Evidência no código

<!-- evidencia:app/bootstrap.py:build_service -->
[app/bootstrap.py:8–13](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/bootstrap.py#L8-L13)

```python
def build_service(store: SQLiteStore) -> OrderService:
    events = EventPublisher()
    events.subscribe(AuditObserver(store))
    events.subscribe(NotificationObserver(store))
    shipping = ShippingCalculator({"economy": EconomyShipping(), "express": ExpressShipping()})
    return OrderService(store, store, store, shipping, OrderLifecycle(), events)
```
<!-- /evidencia -->
