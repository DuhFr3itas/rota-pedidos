# ADR-0001 — Adotar monolito em camadas

**Status:** Aceito no desenho inicial (ratificar em PR do grupo).

## Contexto
Uma operação local exige regras de estoque e pedido consistentes sem infraestrutura distribuída.

## Decisão
Um processo Python CLI com módulos internos e um arquivo SQLite.

## Alternativas consideradas e descartadas
Microsserviços: coordenação e implantação desnecessárias. Eventos distribuídos: broker e consistência eventual sem necessidade.

## Consequências positivas
Execução simples e chamadas locais.

## Consequências negativas
Escala e implantação não independentes.

## PR de implementação
<!-- pr:0001 -->Pendente de PR real no GitHub.<!-- /pr -->

## Evidência no código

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
