# ADR-0002 — Persistir com SQLite e transações

**Status:** Aceito no desenho inicial (ratificar em PR do grupo).

## Contexto
Reserva, pedido e histórico precisam ser atômicos e persistentes.

## Decisão
SQLite com chaves estrangeiras, restrições e transação BEGIN IMMEDIATE para os casos de uso.

## Alternativas consideradas e descartadas
Arquivos JSON: atomicidade entre registros difícil. PostgreSQL: servidor e operação adicionais para uso local.

## Consequências positivas
Rollback conjunto, banco portátil e atualização condicional de estoque.

## Consequências negativas
Um escritor por vez; arquivo local exige política de backup externa.

## PR de implementação
<!-- pr:0002 -->Pendente de PR real no GitHub.<!-- /pr -->

## Evidência no código

<!-- evidencia:app/infrastructure/database.py:SQLiteStore.transaction -->
[app/infrastructure/database.py:37–46](../app/infrastructure/database.py#L37-L46)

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
<!-- /evidencia -->

<!-- evidencia:app/infrastructure/database.py:SQLiteStore.reserve -->
[app/infrastructure/database.py:60–66](../app/infrastructure/database.py#L60-L66)

```python
    def reserve(self, sku: str, quantity: int) -> None:
        cursor = self.connection.execute(
            "UPDATE inventory SET quantity = quantity - ? WHERE sku = ? AND quantity >= ?",
            (quantity, sku, quantity),
        )
        if cursor.rowcount != 1:
            raise BusinessError("Estoque insuficiente ou produto inexistente.")
```
<!-- /evidencia -->
