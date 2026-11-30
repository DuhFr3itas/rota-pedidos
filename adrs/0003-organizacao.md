# ADR-0003 — Separar camadas e portas

**Status:** Aceito no desenho inicial (ratificar em PR do grupo).

## Contexto
Frete, estados e persistência mudam por motivos diferentes.

## Decisão
Domínio, aplicação, infraestrutura e CLI; dependências injetadas na composição e contratos Protocol.

## Alternativas consideradas e descartadas
Scripts sem camadas: lógica e SQL misturados. Hexagonal estrita: mais adaptadores para consultas administrativas simples.

## Consequências positivas
Regras independentes de SQLite; facilidade de testes e extensão.

## Consequências negativas
Mais arquivos e indireção; CLI administrativa acessa infraestrutura diretamente.

## PR de implementação
<!-- pr:0003 -->Pendente de PR real no GitHub.<!-- /pr -->

## Evidência no código

<!-- evidencia:app/application/service.py:OrderService.__init__ -->
[app/application/service.py:19–33](../app/application/service.py#L19-L33)

```python
    def __init__(
        self,
        inventory: InventoryPort,
        orders: OrderPort,
        unit_of_work: TransactionPort,
        shipping: ShippingCalculator,
        lifecycle: OrderLifecycle,
        events: EventPublisher,
    ):
        self.inventory = inventory
        self.orders = orders
        self.unit_of_work = unit_of_work
        self.shipping = shipping
        self.lifecycle = lifecycle
        self.events = events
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
