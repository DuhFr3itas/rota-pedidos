# ADR-0005 — Eventos síncronos internos

**Status:** Proposto (ratificar no PR).

## Contexto
Mudanças de pedidos exigem auditoria e notificações.

## Decisão
Observer síncrono; a futura integração deve publicar na transação do pedido.

## Alternativas consideradas
Chamadas diretas: acoplamento. Broker: complexidade e consistência eventual.

## Consequências
Benefício: extensibilidade. Custo: falha do observador propaga ao chamador.

## PR
Pendente: incluir o link do PR real após publicação.

## Evidências
[app/application/events.py: L18–L20](../app/application/events.py#L18-L20)

```python
    def publish(self, event: OrderEvent) -> None:
        for observer in self.observers:
            observer.update(event)
```
