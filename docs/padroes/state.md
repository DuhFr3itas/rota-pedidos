# State — comportamental

O pedido pendente pode ser despachado ou cancelado; o despachado pode ser entregue. Estados encerrados recusam ações. Cada estado encapsula suas regras. A transição de cancelamento sinaliza devolução do estoque, executada pelo serviço de pedidos na mesma transação. Benefício: regras isoladas. Custo: mais classes e um mapa de estados.

O padrão foi implementado no [PR #4](https://github.com/DuhFr3itas/rota-pedidos/pull/4)
e integrado ao serviço no [PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5).

## Evidências

<!-- evidencia:app/domain/states.py:PendingState -->
[app/domain/states.py:21–27](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/states.py#L21-L27)

```python
class PendingState:
    def change(self, action: str) -> Transition:
        if action == "dispatch":
            return Transition("DISPATCHED")
        if action == "cancel":
            return Transition("CANCELLED", restore_stock=True)
        raise forbidden(action)
```
<!-- /evidencia -->

<!-- evidencia:app/domain/states.py:DispatchedState -->
[app/domain/states.py:30–34](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/states.py#L30-L34)

```python
class DispatchedState:
    def change(self, action: str) -> Transition:
        if action == "deliver":
            return Transition("DELIVERED")
        raise forbidden(action)
```
<!-- /evidencia -->

<!-- evidencia:app/domain/states.py:ClosedState -->
[app/domain/states.py:37–39](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/states.py#L37-L39)

```python
class ClosedState:
    def change(self, action: str) -> Transition:
        raise forbidden(action)
```
<!-- /evidencia -->

<!-- evidencia:app/domain/states.py:OrderLifecycle.transition -->
[app/domain/states.py:51–55](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/states.py#L51-L55)

```python
    def transition(self, status: str, action: str) -> Transition:
        state = self.states.get(status)
        if state is None:
            raise BusinessError(f"Estado desconhecido: {status}.")
        return state.change(action)
```
<!-- /evidencia -->

## Diagrama

```mermaid
classDiagram
    class OrderState {
        <<interface>>
        +change(action) Transition
    }
    OrderState <|.. PendingState
    OrderState <|.. DispatchedState
    OrderState <|.. ClosedState
    OrderLifecycle o--> OrderState
```

## Integração e verificação

O serviço consulta o estado, devolve o estoque quando indicado e publica a mudança
antes de confirmar a transação:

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

Execute `python -m unittest tests.test_states tests.test_orders -v` para verificar
transições permitidas e proibidas, entrega e cancelamento com devolução única de estoque.
