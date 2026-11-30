# 3. Arquitetura

## Plano macro: monolito em camadas (ADR-0001)

**Quando adotar:** domínio pequeno, uma equipe, execução local e operações que exigem atomicidade. **Quando evitar:** necessidade de implantar componentes separadamente, grande concorrência de escrita ou equipes autônomas. **Custo real:** acoplamento de implantação e escala, além do cuidado para manter fronteiras internas; em contrapartida, não há rede entre componentes nem operação de vários serviços.

A unidade implantável é um processo CLI; o SQLite é um arquivo persistente local, não um microsserviço. O ponto de composição monta a aplicação inteira.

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

## Plano interno: camadas com portas (ADR-0003)

| Parte | Pasta/arquivo | Responsabilidade |
| --- | --- | --- |
| Interface | `app/cli.py`, `app/__main__.py` | Argumentos, respostas e erros |
| Composição | `app/bootstrap.py` | Instanciar e conectar implementações |
| Aplicação | `app/application/` | Casos de uso, portas e eventos |
| Domínio | `app/domain/` | Modelos, frete e transições |
| Infraestrutura | `app/infrastructure/` | SQL, transações e persistência |

O serviço depende de portas; a infraestrutura implementa seus contratos estruturalmente. A CLI acessa diretamente a infraestrutura nas consultas administrativas, uma simplificação consciente; não alegamos Clean Architecture estrita.

<!-- evidencia:app/application/service.py:OrderService.__init__ -->
[app/application/service.py:19–33](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/service.py#L19-L33)

```python
    def __init__(
        self,
        inventory: InventoryPort,
        orders: OrderPort,
        unit_of_work: TransactionPort,
        shipping: ShippingCalculator,
        lifecycle: OrderLifecycle,
        events: EventPublisher,
    ):
        self.inventory = inventory
        self.orders = orders
        self.unit_of_work = unit_of_work
        self.shipping = shipping
        self.lifecycle = lifecycle
        self.events = events
```
<!-- /evidencia -->

<!-- evidencia:app/application/ports.py:InventoryPort -->
[app/application/ports.py:7–9](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/ports.py#L7-L9)

```python
class InventoryPort(Protocol):
    def reserve(self, sku: str, quantity: int) -> None: ...
    def restore(self, sku: str, quantity: int) -> None: ...
```
<!-- /evidencia -->

Fonte: [`diagrams/organizacao-interna.mmd`](../diagrams/organizacao-interna.mmd).

```mermaid
flowchart TD
    CLI[Interface CLI] -->|chamada| Bootstrap[Composição]
    CLI -->|chamada| App[Aplicação]
    CLI -->|chamada administrativa| Infra[Infraestrutura SQLite]
    Bootstrap -->|injeta| App
    Bootstrap -->|injeta| Infra
    App -->|chamada| Domain[Domínio]
    App -->|depende de| Ports[Portas da aplicação]
    Infra -.->|implementa estruturalmente| Ports
    Infra -->|usa modelos| Domain
    Infra -->|arquivo| DB[(SQLite)]
```

## Estilos considerados e descartados

- **Microsserviços:** separar estoque e pedidos permitiria escalar cada serviço, mas uma reserva exigiria coordenação distribuída, mais implantação e tratamento de falhas. Não se justifica para um operador local.
- **Arquitetura orientada a eventos distribuída:** um broker permitiria consumo assíncrono, mas adicionaria entrega, idempotência, consistência eventual e monitoramento. Preferimos eventos síncronos internos com transação única (ADR-0005). Observer não transforma o sistema em arquitetura distribuída.

## C4 — contexto

Fonte: [`diagrams/c4-contexto.mmd`](../diagrams/c4-contexto.mmd).

```mermaid
C4Context
    title RotaPedidos - Contexto
    Person(operator, "Operador logístico", "Controla estoque e expedição")
    System(rota, "RotaPedidos", "Gerencia pedidos, frete e histórico")
    Rel(operator, rota, "Comandos e consultas", "chamada CLI")
```

## C4 — contêineres

Fonte: [`diagrams/c4-containeres.mmd`](../diagrams/c4-containeres.mmd).

```mermaid
C4Container
    title RotaPedidos - Contêineres
    Person(operator, "Operador logístico")
    System_Boundary(system, "RotaPedidos") {
        Container(cli, "Aplicação CLI", "Python 3.11+", "Regras de pedidos e comandos")
        ContainerDb(db, "Banco local", "SQLite", "Estoque, pedidos, auditoria e notificações")
    }
    Rel(operator, cli, "Executa operações", "chamada CLI")
    Rel(cli, db, "Lê e grava dados", "arquivo SQLite / SQL")
```

## C4 — componentes

Fonte: [`diagrams/c4-componentes.mmd`](../diagrams/c4-componentes.mmd).

```mermaid
C4Component
    title RotaPedidos - Componentes da aplicação
    Container_Boundary(cli, "Aplicação CLI") {
        Component(interface, "CLI", "app/cli.py", "Entrada, saída e logs")
        Component(bootstrap, "Composição", "app/bootstrap.py", "Monta dependências")
        Component(service, "Serviço de pedidos", "app/application/service.py", "Coordena casos de uso")
        Component(domain, "Regras de domínio", "app/domain/", "Frete e ciclo de vida")
        Component(events, "Publicador e observadores", "app/application/events.py", "Distribui eventos")
        Component(store, "Persistência", "app/infrastructure/database.py", "Implementa portas")
    }
    ContainerDb(db, "SQLite", "Arquivo local")
    Rel(interface, bootstrap, "Monta serviço", "chamada")
    Rel(interface, service, "Executa casos de uso", "chamada")
    Rel(interface, store, "Consultas e inicialização", "chamada")
    Rel(bootstrap, store, "Injeta dependência", "chamada")
    Rel(service, domain, "Calcula e valida", "chamada")
    Rel(service, store, "Usa portas", "chamada")
    Rel(service, events, "Publica mudança", "evento síncrono")
    Rel(events, store, "Registra efeitos", "chamada")
    Rel(store, db, "Persiste", "arquivo SQLite / SQL")
```

## Sequência — criação de pedido

Fonte: [`diagrams/sequencia.mmd`](../diagrams/sequencia.mmd).

```mermaid
sequenceDiagram
    actor O as Operador
    participant C as CLI
    participant S as OrderService
    participant F as ShippingCalculator
    participant B as SQLiteStore
    participant P as EventPublisher
    participant A as AuditObserver
    participant N as NotificationObserver
    O->>C: create SKU quantidade modo distância
    C->>S: create(request)
    S->>F: quote()
    F-->>S: valor em centavos
    S->>B: BEGIN IMMEDIATE
    S->>B: reserve()
    alt Estoque disponível
        S->>B: create()
        S->>P: publish(OrderEvent)
        P->>A: update(event)
        A->>B: audit(event)
        P->>N: update(event)
        N->>B: notify(event)
        S->>B: COMMIT
        S-->>C: Order
        C-->>O: JSON do pedido
    else Estoque insuficiente
        S->>B: ROLLBACK
        S-->>C: BusinessError
        C-->>O: erro e código 1
    end
    Note over S,B: Falha em qualquer observador também provoca rollback
```

<!-- evidencia:app/application/service.py:OrderService.create -->
[app/application/service.py:35–43](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/service.py#L35-L43)

```python
    def create(self, request: CreateOrder) -> Order:
        if not request.sku.strip():
            raise BusinessError("SKU obrigatório.")
        freight = self.shipping.quote(request.mode, request.quantity, request.distance_km)
        with self.unit_of_work.transaction():
            self.inventory.reserve(request.sku, request.quantity)
            order = self.orders.create(request.sku, request.quantity, request.mode, freight)
            self.events.publish(OrderEvent(order.id, order.status))
        return order
```
<!-- /evidencia -->

<!-- evidencia:app/application/events.py:EventPublisher.publish -->
[app/application/events.py:18–20](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/events.py#L18-L20)

```python
    def publish(self, event: OrderEvent) -> None:
        for observer in self.observers:
            observer.update(event)
```
<!-- /evidencia -->

O contexto corresponde aos comandos declarados na interface, e a persistência aos métodos da infraestrutura.

<!-- evidencia:app/cli.py:parser -->
[app/cli.py:14–32](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/cli.py#L14-L32)

```python
def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="RotaPedidos | gestão de pedidos e expedição")
    root.add_argument("--db", default="orders.db", help="Arquivo SQLite")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    stock = commands.add_parser("stock")
    stock.add_argument("sku")
    stock.add_argument("quantity", type=int)
    create = commands.add_parser("create")
    create.add_argument("sku")
    create.add_argument("quantity", type=int)
    create.add_argument("mode", choices=["economy", "express"])
    create.add_argument("distance_km", type=int)
    for name in ("dispatch", "deliver", "cancel", "history"):
        command = commands.add_parser(name)
        command.add_argument("order_id", type=int)
    for name in ("inventory", "orders", "health"):
        commands.add_parser(name)
    return root
```
<!-- /evidencia -->

<!-- evidencia:app/infrastructure/database.py:SQLiteStore.create -->
[app/infrastructure/database.py:79–85](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/infrastructure/database.py#L79-L85)

```python
    def create(self, sku: str, quantity: int, mode: str, freight: int) -> Order:
        cursor = self.connection.execute(
            "INSERT INTO orders(sku, quantity, shipping, freight_cents, status) "
            "VALUES (?, ?, ?, ?, 'PENDING')",
            (sku, quantity, mode, freight),
        )
        return self.get(cursor.lastrowid)
```
<!-- /evidencia -->
