# 4. SOLID

## S — Single Responsibility Principle

`EconomyShipping` só calcula seu preço; `OrderService.create` coordena o caso de uso sem conter fórmulas de frete. Uma alteração comercial no cálculo econômico não obriga a mudar a persistência nem o serviço.

<!-- evidencia:app/domain/shipping.py:EconomyShipping -->
[app/domain/shipping.py:10–12](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L10-L12)

```python
class EconomyShipping:
    def calculate(self, quantity: int, distance_km: int) -> int:
        return 500 + 100 * quantity + 15 * distance_km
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

## O — Open/Closed Principle

`ShippingCalculator.quote` busca uma estratégia registrada. Para uma nova tarifa, implementamos `calculate` e registramos a nova classe na composição (e liberamos a opção na CLI); o calculador e o caso de uso permanecem fechados à alteração. A configuração muda, não a lógica de cálculo.

<!-- evidencia:app/domain/shipping.py:ShippingCalculator.quote -->
[app/domain/shipping.py:24–30](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L24-L30)

```python
    def quote(self, mode: str, quantity: int, distance_km: int) -> int:
        if quantity <= 0 or distance_km <= 0:
            raise BusinessError("Quantidade e distância devem ser positivas.")
        strategy = self.strategies.get(mode)
        if strategy is None:
            raise BusinessError(f"Modalidade de frete desconhecida: {mode}.")
        return strategy.calculate(quantity, distance_km)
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

## L — Liskov Substitution Principle

As duas estratégias aceitam os mesmos argumentos positivos e retornam um inteiro em centavos, sem exigir condições adicionais. O calculador pode usar qualquer uma sem modificar o contrato. O teste verifica ambas pelo mesmo método público.

<!-- evidencia:app/domain/shipping.py:ShippingStrategy -->
[app/domain/shipping.py:6–7](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L6-L7)

```python
class ShippingStrategy(Protocol):
    def calculate(self, quantity: int, distance_km: int) -> int: ...
```
<!-- /evidencia -->

<!-- evidencia:app/domain/shipping.py:EconomyShipping -->
[app/domain/shipping.py:10–12](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L10-L12)

```python
class EconomyShipping:
    def calculate(self, quantity: int, distance_km: int) -> int:
        return 500 + 100 * quantity + 15 * distance_km
```
<!-- /evidencia -->

<!-- evidencia:app/domain/shipping.py:ExpressShipping -->
[app/domain/shipping.py:15–17](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L15-L17)

```python
class ExpressShipping:
    def calculate(self, quantity: int, distance_km: int) -> int:
        return 1200 + 200 * quantity + 35 * distance_km
```
<!-- /evidencia -->

<!-- evidencia:tests/test_orders.py:OrderTests.test_shipping_strategies -->
[tests/test_orders.py:26–31](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/tests/test_orders.py#L26-L31)

```python
    def test_shipping_strategies(self):
        calculator = ShippingCalculator(
            {"economy": EconomyShipping(), "express": ExpressShipping()}
        )
        self.assertEqual(calculator.quote("economy", 3, 20), 1100)
        self.assertEqual(calculator.quote("express", 3, 20), 2500)
```
<!-- /evidencia -->

## I — Interface Segregation Principle

O serviço recebe portas de estoque, pedido e transação separadas, em vez de uma interface única com consultas administrativas e notificações. Uma implementação de estoque só precisa oferecer reserva e devolução; não é obrigada a implementar histórico ou criação de pedido.

<!-- evidencia:app/application/ports.py:InventoryPort -->
[app/application/ports.py:7–9](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/ports.py#L7-L9)

```python
class InventoryPort(Protocol):
    def reserve(self, sku: str, quantity: int) -> None: ...
    def restore(self, sku: str, quantity: int) -> None: ...
```
<!-- /evidencia -->

<!-- evidencia:app/application/ports.py:OrderPort -->
[app/application/ports.py:12–15](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/ports.py#L12-L15)

```python
class OrderPort(Protocol):
    def create(self, sku: str, quantity: int, mode: str, freight: int) -> Order: ...
    def get(self, order_id: int) -> Order: ...
    def update_status(self, order_id: int, status: str) -> Order: ...
```
<!-- /evidencia -->

<!-- evidencia:app/application/ports.py:TransactionPort -->
[app/application/ports.py:23–24](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/ports.py#L23-L24)

```python
class TransactionPort(Protocol):
    def transaction(self) -> AbstractContextManager[None]: ...
```
<!-- /evidencia -->

## D — Dependency Inversion Principle

`OrderService` conhece os contratos `InventoryPort`, `OrderPort` e `TransactionPort`, não importa SQLite. A composição fornece o adaptador concreto. Isso permite trocar a persistência nos casos de uso, desde que o novo adaptador mantenha a semântica transacional. A CLI, por ser fronteira de composição, conhece a implementação concreta.

<!-- evidencia:app/application/service.py:OrderService.__init__ -->
[app/application/service.py:19–33](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/service.py#L19-L33)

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
