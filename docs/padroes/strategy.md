# Strategy no cálculo de frete

## Problema

As modalidades econômica e expressa usam fórmulas diferentes. A seleção da modalidade
precisa permitir trocar o cálculo sem espalhar condições pelo futuro serviço de pedidos.

## Participantes

As classes estão em [app/domain/shipping.py](../../app/domain/shipping.py).

| Participante | Responsabilidade |
| --- | --- |
| `ShippingStrategy` | Definir o contrato `calculate(quantity, distance_km)` |
| `EconomyShipping` | Calcular o frete econômico em centavos |
| `ExpressShipping` | Calcular o frete expresso em centavos |
| `ShippingCalculator` | Validar os dados e delegar o cálculo à modalidade registrada |

O calculador recebe um dicionário de estratégias. O método `quote` rejeita quantidade ou
distância não positiva e modalidade desconhecida com `BusinessError`. Depois, chama
`calculate` na estratégia selecionada.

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
[tests/test_shipping.py](../../tests/test_shipping.py) verificam as tarifas econômica e
expressa, a variação de quantidade e distância, as entradas não positivas e a modalidade
desconhecida. Eles não precisam de persistência ou do fluxo de pedidos.
