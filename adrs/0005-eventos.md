# ADR-0005 — Publicar eventos internos síncronos

**Status:** Aceito; implementação incorporada à `main` nos PRs abaixo.

## Contexto
Criação e alterações de pedido exigem auditoria e registro de notificação.

## Decisão
Observer com dois inscritos locais, executados na mesma transação; falhas desfazem o pedido.

## Alternativas consideradas e descartadas
Chamadas diretas aos dois efeitos: serviço conhece cada reação. Broker assíncrono: consistência eventual e maior operação.

## Consequências positivas
Reações extensíveis e histórico consistente.

## Consequências negativas
Um observador lento ou com falha afeta toda a operação; adequado apenas a efeitos locais.

## PR de implementação
<!-- pr:0005 -->[PR #4](https://github.com/DuhFr3itas/rota-pedidos/pull/4) — publicador e observadores; [PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5) — publicação dentro da transação dos casos de uso.<!-- /pr -->

Registro original da decisão: [PR #3](https://github.com/DuhFr3itas/rota-pedidos/pull/3). Os links acima identificam os PRs que implementaram a decisão.

## Evidência no código

<!-- evidencia:app/application/events.py:EventPublisher.publish -->
[app/application/events.py:18–20](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L18-L20)

```python
    def publish(self, event: OrderEvent) -> None:
        for observer in self.observers:
            observer.update(event)
```
<!-- /evidencia -->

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
