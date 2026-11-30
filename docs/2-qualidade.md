# 2. Atributos de qualidade

Selecionamos três características do modelo ISO/IEC 25010:2023, considerando uma operação local. As metas são verificações propostas, não resultados de produção.

## Confiabilidade — ADR-0002 e ADR-0005

Estoque, pedido e histórico não podem divergir. É mais importante que a escalabilidade distribuída neste contexto. A transação envolve toda a alteração, inclusive os observadores. Meta: todos os cenários de falha dos testes devem preservar o estado anterior, sem estoque negativo e sem auditoria órfã.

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

<!-- evidencia:tests/test_orders.py:OrderTests.test_observer_failure_rolls_back -->
[tests/test_orders.py:68–79](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/tests/test_orders.py#L68-L79)

```python
    def test_observer_failure_rolls_back(self):
        self.service.events.subscribe(FailingObserver())
        with self.assertRaises(RuntimeError):
            self.create()
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)
        self.assertEqual(self.store.list_orders(), [])
        self.assertEqual(
            self.store.connection.execute("SELECT COUNT(*) FROM audit").fetchone()[0], 0
        )
        self.assertEqual(
            self.store.connection.execute("SELECT COUNT(*) FROM notifications").fetchone()[0], 0
        )
```
<!-- /evidencia -->

## Manutenibilidade — ADR-0003

As modalidades de frete e regras de estado podem mudar. Priorizamos a facilidade de extensão sobre a redução do número de arquivos. Meta observável: uma terceira modalidade deve ser adicionada com uma classe e registro na composição, sem alterar o algoritmo do serviço de pedidos nem `ShippingCalculator.quote`.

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

## Eficiência de desempenho — ADR-0001 e ADR-0004

Para um operador local, responder sem depender de chamadas remotas é mais relevante que suportar múltiplas regiões. A reserva usa um UPDATE condicional e a chave primária do SKU. Meta proposta: p95 inferior a 200 ms em 100 criações sequenciais, medido pelo campo `duration_ms` do log em máquina local com estoque preparado. Não foi feito benchmark de 100 operações; a meta não é apresentada como atingida.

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

<!-- evidencia:app/cli.py:log -->
[app/cli.py:62–69](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/cli.py#L62-L69)

```python
def log(command: str, status: str, started: float) -> None:
    entry = {
        "event": "command_finished",
        "command": command,
        "status": status,
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
    }
    print(json.dumps(entry), file=sys.stderr)
```
<!-- /evidencia -->

## Trade-off (ADR-0002)

Adotamos SQLite com transações `BEGIN IMMEDIATE`: ganha-se consistência e simplicidade de implantação, mas gravações concorrentes são serializadas. Sob forte concorrência, o tempo de espera cresce e a escalabilidade piora. O timeout de conexão limita a espera; a implantação não promete atender vários operadores simultaneamente. Não há replicação nem alta disponibilidade.

<!-- evidencia:app/infrastructure/database.py:SQLiteStore.__init__ -->
[app/infrastructure/database.py:29–32](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/infrastructure/database.py#L29-L32)

```python
    def __init__(self, path: str):
        self.connection = sqlite3.connect(path, timeout=5, isolation_level=None)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
```
<!-- /evidencia -->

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
