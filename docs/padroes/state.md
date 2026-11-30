# State — comportamental

O pedido pendente pode ser despachado ou cancelado; o despachado pode ser entregue. Estados encerrados recusam ações. Cada estado encapsula suas regras. A transição de cancelamento sinaliza devolução do estoque, que será executada pelo serviço de pedidos quando integrado. Benefício: regras isoladas. Custo: mais classes e um mapa de estados.

## Evidências

[app/domain/states.py: L21–L27](../../app/domain/states.py#L21-L27)

```python
class PendingState:
    def change(self, action: str) -> Transition:
        if action == "dispatch":
            return Transition("DISPATCHED")
        if action == "cancel":
            return Transition("CANCELLED", restore_stock=True)
        raise forbidden(action)
```

[app/domain/states.py: L30–L34](../../app/domain/states.py#L30-L34)

```python
class DispatchedState:
    def change(self, action: str) -> Transition:
        if action == "deliver":
            return Transition("DELIVERED")
        raise forbidden(action)
```

[app/domain/states.py: L37–L39](../../app/domain/states.py#L37-L39)

```python
class ClosedState:
    def change(self, action: str) -> Transition:
        raise forbidden(action)
```

[app/domain/states.py: L51–L55](../../app/domain/states.py#L51-L55)

```python
    def transition(self, status: str, action: str) -> Transition:
        state = self.states.get(status)
        if state is None:
            raise BusinessError(f"Estado desconhecido: {status}.")
        return state.change(action)
```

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

Referências locais devem ser convertidas em links permanentes após o merge.
