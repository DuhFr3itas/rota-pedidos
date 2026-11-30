# ADR-0005 — Publicar eventos internos síncronos

**Status:** Aceito no desenho inicial (ratificar em PR do grupo).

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
<!-- pr:0005 -->Pendente de PR real no GitHub.<!-- /pr -->

## Evidência no código

<!-- evidencia:app/application/events.py:EventPublisher.publish -->
[app/application/events.py:18–20](../app/application/events.py#L18-L20)

```python
    def publish(self, event: OrderEvent) -> None:
        for observer in self.observers:
            observer.update(event)
```
<!-- /evidencia -->

<!-- evidencia:app/bootstrap.py:build_service -->
[app/bootstrap.py:8–13](../app/bootstrap.py#L8-L13)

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
[app/application/service.py:35–43](../app/application/service.py#L35-L43)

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
