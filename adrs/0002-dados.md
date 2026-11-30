# ADR-0002 — Persistência SQLite

**Status:** Proposto (ratificar no PR).

## Contexto
Estoque e pedidos exigem consistência.

## Decisão
SQLite, chaves estrangeiras e transações explícitas.

## Alternativas consideradas
JSON: atomicidade difícil. PostgreSQL: infraestrutura adicional.

## Consequências
Benefício: rollback e instalação simples. Custo: gravações serializadas.

## PR
Pendente: incluir o link do PR real após publicação.

## Evidências
[app/infrastructure/database.py: L37–L46](../app/infrastructure/database.py#L37-L46)

```python
    @contextmanager
    def transaction(self) -> Iterator[None]:
        # A reserva e os registros do pedido devem ser confirmados juntos.
        self.connection.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.connection.commit()
        except BaseException:
            self.connection.rollback()
            raise
```

[app/infrastructure/database.py: L60–L68](../app/infrastructure/database.py#L60-L68)

```python
    def reserve(self, sku: str, quantity: int) -> None:
        if quantity <= 0:
            raise BusinessError("Quantidade deve ser positiva.")
        cursor = self.connection.execute(
            "UPDATE inventory SET quantity = quantity - ? WHERE sku = ? AND quantity >= ?",
            (quantity, sku, quantity),
        )
        if cursor.rowcount != 1:
            raise BusinessError("Estoque insuficiente ou produto inexistente.")
```
