# 5. Clean Code

## Nomes claros

`reserve`, `restore` e `freight_cents` deixam claro o efeito e a unidade. O modelo não usa nomes genéricos como `x` ou `valor`.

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

<!-- evidencia:app/domain/models.py:Order -->
[app/domain/models.py:8–15](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/models.py#L8-L15)

```python
@dataclass(frozen=True)
class Order:
    id: int
    sku: str
    quantity: int
    shipping: str
    freight_cents: int
    status: str
```
<!-- /evidencia -->

## Funções pequenas e parâmetros

`OrderService.create` recebe um objeto `CreateOrder` em vez de quatro parâmetros soltos. O cálculo tem dois parâmetros de negócio; cada método executa uma operação bem delimitada. O construtor do serviço tem várias dependências explícitas, custo consciente da injeção.

<!-- evidencia:app/application/service.py:CreateOrder -->
[app/application/service.py:10–15](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/service.py#L10-L15)

```python
@dataclass(frozen=True)
class CreateOrder:
    sku: str
    quantity: int
    mode: str
    distance_km: int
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

## Ausência de duplicação relevante

A transação concentra commit e rollback, reutilizados na criação e em mudanças de estado. Não há repetição da lógica de confirmação nos casos de uso.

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

## Baixo acoplamento e alta coesão

O publicador não conhece a auditoria ou o registro de notificações. Cada observador tem uma função, e o serviço usa um único mecanismo de publicação.

<!-- evidencia:app/application/events.py:EventPublisher -->
[app/application/events.py:11–20](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L11-L20)

```python
class EventPublisher:
    def __init__(self):
        self.observers: list[Observer] = []

    def subscribe(self, observer: Observer) -> None:
        self.observers.append(observer)

    def publish(self, event: OrderEvent) -> None:
        for observer in self.observers:
            observer.update(event)
```
<!-- /evidencia -->

<!-- evidencia:app/application/events.py:AuditObserver -->
[app/application/events.py:23–28](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L23-L28)

```python
class AuditObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.audit(event)
```
<!-- /evidencia -->

<!-- evidencia:app/application/events.py:NotificationObserver -->
[app/application/events.py:31–36](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L31-L36)

```python
class NotificationObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.notify(event)
```
<!-- /evidencia -->

## Comentários explicam o porquê

O comentário da transação explica a necessidade de atomicidade, não apenas traduz o `BEGIN IMMEDIATE`.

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

## Tratamento de erros explícito

O estoque insuficiente gera `BusinessError`; a fronteira captura erros esperados e devolve código diferente de zero, com mensagem e log. A transação desfaz alterações em caso de exceção; falhas inesperadas propagam-se para não serem ocultadas.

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

<!-- evidencia:app/cli.py:main -->
[app/cli.py:72–90](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/cli.py#L72-L90)

```python
def main() -> int:
    args = parser().parse_args()
    started = time.perf_counter()
    store = None
    try:
        store = SQLiteStore(args.db)
        if args.command == "init":
            store.initialize()
        result = execute(args, store)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        log(args.command, "ok", started)
        return 0
    except (BusinessError, sqlite3.Error) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        log(args.command, "error", started)
        return 1
    finally:
        if store is not None:
            store.close()
```
<!-- /evidencia -->

## Code smells e refatoração

O desenho evita **Long Parameter List** com `CreateOrder`, **Switch Statements** dispersos com State e Strategy (uma seleção de comandos na interface continua adequada) e **Duplicate Code** no gerenciamento transacional. São escolhas do código atual, não alegações de refatorações históricas: não há PR anterior comprovando um antes/depois. Se o grupo refatorar, deve citar o PR real.

## Linter e formatador

Ruff 0.11.13, fixado em `requirements-dev.txt`: `E4/E7/E9` (erros de estilo e sintaxe), `F` (Pyflakes), `I` (ordenação de imports), `B` (Bugbear) e `UP` (modernização). Formatação com aspas duplas e largura 100. Execute `python -m ruff check .` e `python -m ruff format --check .`. O workflow roda ambos e os testes nos PRs para `main` e nos pushes nessa branch.


<!-- evidencia:pyproject.toml:all -->
[pyproject.toml:1–10](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/pyproject.toml#L1-L10)

```toml
[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
select = ["E4", "E7", "E9", "F", "I", "B", "UP"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```
<!-- /evidencia -->

<!-- evidencia:.github/workflows/ci.yml:all -->
[.github/workflows/ci.yml:1–25](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/.github/workflows/ci.yml#L1-L25)

```yaml
name: CI

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: python -m pip install -r requirements-dev.txt
      - run: ruff check .
      - run: ruff format --check .
      - name: Executar testes
        if: ${{ hashFiles('tests/test_*.py') != '' }}
        run: python -m unittest discover -v
```
<!-- /evidencia -->

## Testes

`python -m unittest discover -v`: 24 testes executados com sucesso com Python 3.14.7. São cinco testes de frete, quatro de estados, quatro de persistência, um de eventos e dez de integração de pedidos. Cobrem tarifas, reserva, falta de estoque, cancelamento, despacho, entrega, transições inválidas, rollback por falha de observador, quantidade inválida, modalidade desconhecida e pedido inexistente. Os testes de persistência usam SQLite em memória. A CI está configurada para Python 3.11; seu resultado remoto precisa ser conferido separadamente.

<!-- evidencia:tests/test_orders.py:OrderTests.test_cancel_restores_stock_once -->
[tests/test_orders.py:47–52](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/tests/test_orders.py#L47-L52)

```python
    def test_cancel_restores_stock_once(self):
        order = self.create()
        self.assertEqual(self.service.change(order.id, "cancel").status, "CANCELLED")
        with self.assertRaises(BusinessError):
            self.service.change(order.id, "cancel")
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)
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
