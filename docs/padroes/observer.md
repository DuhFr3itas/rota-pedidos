# Observer — comportamental

Auditoria e notificações internas são reações a eventos de pedidos. O publicador distribui eventos aos inscritos sem conhecer suas implementações. O benefício é acrescentar reações sem modificar o publicador; o custo é a indireção e a propagação síncrona de falhas. A integração com o serviço de pedidos ainda será realizada.

## Evidências

[app/application/events.py: L11–L20](../../app/application/events.py#L11-L20)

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

[app/application/events.py: L23–L28](../../app/application/events.py#L23-L28)

```python
class AuditObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.audit(event)
```

[app/application/events.py: L31–L36](../../app/application/events.py#L31-L36)

```python
class NotificationObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.notify(event)
```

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

Referências locais devem ser convertidas em links permanentes após o merge.
