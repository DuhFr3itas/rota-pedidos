from dataclasses import dataclass
from typing import Protocol

from app.domain.models import BusinessError


@dataclass(frozen=True)
class Transition:
    status: str
    restore_stock: bool = False


class OrderState(Protocol):
    def change(self, action: str) -> Transition: ...


def forbidden(action: str) -> BusinessError:
    return BusinessError(f"Ação {action} não permitida no estado atual.")


class PendingState:
    def change(self, action: str) -> Transition:
        if action == "dispatch":
            return Transition("DISPATCHED")
        if action == "cancel":
            return Transition("CANCELLED", restore_stock=True)
        raise forbidden(action)


class DispatchedState:
    def change(self, action: str) -> Transition:
        if action == "deliver":
            return Transition("DELIVERED")
        raise forbidden(action)


class ClosedState:
    def change(self, action: str) -> Transition:
        raise forbidden(action)


class OrderLifecycle:
    def __init__(self):
        self.states: dict[str, OrderState] = {
            "PENDING": PendingState(),
            "DISPATCHED": DispatchedState(),
            "DELIVERED": ClosedState(),
            "CANCELLED": ClosedState(),
        }

    def transition(self, status: str, action: str) -> Transition:
        state = self.states.get(status)
        if state is None:
            raise BusinessError(f"Estado desconhecido: {status}.")
        return state.change(action)
