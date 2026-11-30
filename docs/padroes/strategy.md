# Strategy — comportamental

## Problema

As modalidades econômica e expressa usam fórmulas diferentes. A seleção da modalidade
precisa permitir trocar o cálculo sem espalhar condições pelo serviço de pedidos.

## Participantes

As classes estão em [app/domain/shipping.py](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py).

| Participante | Responsabilidade |
| --- | --- |
| `ShippingStrategy` | Definir o contrato `calculate(quantity, distance_km)` |
| `EconomyShipping` | Calcular o frete econômico em centavos |
| `ExpressShipping` | Calcular o frete expresso em centavos |
| `ShippingCalculator` | Validar os dados e delegar o cálculo à modalidade registrada |

O calculador recebe um dicionário de estratégias. O método `quote` rejeita quantidade ou
distância não positiva e modalidade desconhecida com `BusinessError`. Depois, chama
`calculate` na estratégia selecionada.

## Evidências da implementação

O contrato comum permite substituir a modalidade. O calculador valida as entradas e
delega à estratégia registrada; as fórmulas ficam nas implementações concretas.

<!-- evidencia:app/domain/shipping.py:ShippingStrategy -->
[app/domain/shipping.py:6–7](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L6-L7)

```python
class ShippingStrategy(Protocol):
    def calculate(self, quantity: int, distance_km: int) -> int: ...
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

<!-- evidencia:app/domain/shipping.py:ExpressShipping -->
[app/domain/shipping.py:15–17](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L15-L17)

```python
class ExpressShipping:
    def calculate(self, quantity: int, distance_km: int) -> int:
        return 1200 + 200 * quantity + 35 * distance_km
```
<!-- /evidencia -->

<!-- evidencia:app/domain/shipping.py:ShippingCalculator -->
[app/domain/shipping.py:20–30](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/domain/shipping.py#L20-L30)

```python
class ShippingCalculator:
    def __init__(self, strategies: dict[str, ShippingStrategy]):
        self.strategies = strategies

    def quote(self, mode: str, quantity: int, distance_km: int) -> int:
        if quantity <= 0 or distance_km <= 0:
            raise BusinessError("Quantidade e distância devem ser positivas.")
        strategy = self.strategies.get(mode)
        if strategy is None:
            raise BusinessError(f"Modalidade de frete desconhecida: {mode}.")
        return strategy.calculate(quantity, distance_km)
```
<!-- /evidencia -->

O [PR #2](https://github.com/DuhFr3itas/rota-pedidos/pull/2) introduziu o padrão.
O [PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5) conectou o calculador ao
serviço de pedidos. A composição registra as duas modalidades:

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

## Uso independente

Na raiz do repositório, execute `python` e use:

```python
from app.domain.shipping import EconomyShipping, ExpressShipping, ShippingCalculator

calculator = ShippingCalculator(
    {"economy": EconomyShipping(), "express": ExpressShipping()}
)
calculator.quote("economy", 3, 20)  # 1100 centavos: R$ 11,00
calculator.quote("express", 3, 20)  # 2500 centavos: R$ 25,00
```

As tarifas são fictícias. A distância é informada em quilômetros e os resultados são
inteiros em centavos. A validação de entrada fica em `quote`; o uso pela aplicação deve
passar pelo calculador.

## Diagrama

Fonte: [diagrams/strategy.mmd](../../diagrams/strategy.mmd).

```mermaid
classDiagram
    class ShippingStrategy {
        <<interface>>
        +calculate(quantity, distance_km) int
    }
    class EconomyShipping {
        +calculate(quantity, distance_km) int
    }
    class ExpressShipping {
        +calculate(quantity, distance_km) int
    }
    class ShippingCalculator {
        +quote(mode, quantity, distance_km) int
    }
    ShippingStrategy <|.. EconomyShipping
    ShippingStrategy <|.. ExpressShipping
    ShippingCalculator o--> ShippingStrategy
```

## Benefícios e custos

Cada fórmula fica isolada. Uma nova modalidade exige uma classe que cumpra o contrato e
seu registro no dicionário, sem alterar `ShippingCalculator.quote`. Essa separação favorece
a responsabilidade única e a extensão do cálculo.

O custo é manter um contrato, classes concretas e a configuração das modalidades.
Para uma tarifa única e fixa, essa estrutura poderia ser desnecessária.

## Verificação

Execute `python -m unittest tests.test_shipping -v`. Os cinco testes em
[tests/test_shipping.py](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/tests/test_shipping.py) verificam as tarifas econômica e
expressa, a variação de quantidade e distância, as entradas não positivas e a modalidade
desconhecida. Eles não precisam de persistência ou do fluxo de pedidos.
