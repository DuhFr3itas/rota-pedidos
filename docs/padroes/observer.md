# Observer — comportamental

Auditoria e notificações internas são reações a eventos de pedidos. O publicador distribui eventos aos inscritos sem conhecer suas implementações. O benefício é acrescentar reações sem modificar o publicador; o custo é a indireção e a propagação síncrona de falhas. Os observadores participam da transação de criação ou mudança de estado; uma falha desfaz também o pedido e a reserva de estoque.

O padrão foi implementado no [PR #4](https://github.com/DuhFr3itas/rota-pedidos/pull/4)
e integrado ao serviço no [PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5).

## Evidências

<!-- evidencia:app/application/events.py:EventPublisher -->
[app/application/events.py:11–20](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L11-L20)

```python
class EventPublisher:
    def __init__(self):
        self.observers: list[Observer] = []

    def subscribe(self, observer: Observer) -> None:
        self.observers.append(observer)

    def publish(self, event: OrderEvent) -> None:
        for observer in self.observers:
            observer.update(event)
```
<!-- /evidencia -->

<!-- evidencia:app/application/events.py:AuditObserver -->
[app/application/events.py:23–28](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L23-L28)

```python
class AuditObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.audit(event)
```
<!-- /evidencia -->

<!-- evidencia:app/application/events.py:NotificationObserver -->
[app/application/events.py:31–36](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L31-L36)

```python
class NotificationObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.notify(event)
```
<!-- /evidencia -->

## Diagrama

```mermaid
classDiagram
    class Observer {
        <<interface>>
        +update(event)
    }
    Observer <|.. AuditObserver
    Observer <|.. NotificationObserver
    EventPublisher o--> Observer
    AuditObserver --> EventPort
    NotificationObserver --> EventPort
```

## Integração e verificação

A composição inscreve os dois observadores. As notificações são registros locais no
SQLite; não há envio de e-mail ou outro efeito externo.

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

Execute `python -m unittest tests.test_events tests.test_orders -v`. O teste abaixo
comprova que a falha de um observador desfaz os registros da operação inteira:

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
