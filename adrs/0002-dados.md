# ADR-0002 — Persistir com SQLite e transações

**Status:** Aceito; implementação incorporada à `main` nos PRs abaixo.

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
<!-- pr:0002 -->[PR #4](https://github.com/DuhFr3itas/rota-pedidos/pull/4) — SQLite, reserva condicional e transações com rollback.<!-- /pr -->

Registro original da decisão: [PR #3](https://github.com/DuhFr3itas/rota-pedidos/pull/3). Os links acima identificam os PRs que implementaram a decisão.

## Evidência no código

<!-- evidencia:app/infrastructure/database.py:SQLiteStore.transaction -->
[app/infrastructure/database.py:37–46](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/infrastructure/database.py#L37-L46)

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
[app/infrastructure/database.py:60–68](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/infrastructure/database.py#L60-L68)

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
<!-- /evidencia -->
