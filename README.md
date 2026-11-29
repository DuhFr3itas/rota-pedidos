# RotaPedidos

Projeto de gestão de pedidos e expedição para a disciplina de Padrões e Arquitetura de Software.

## Etapa atual

A base compartilhada contém os modelos de pedido e evento (`app/domain/models.py`) e os
contratos de estoque, pedidos, eventos e transações (`app/application/ports.py`).

O cálculo de frete usa o padrão **Strategy**: `ShippingCalculator` seleciona uma implementação
de `ShippingStrategy` pela modalidade, permitindo adicionar outras modalidades sem alterar
o calculador. O [diagrama de classes](diagrams/strategy.mmd) mostra essa organização.

- Econômico (`economy`): `500 + 100 × quantidade + 15 × distância`.
- Expresso (`express`): `1200 + 200 × quantidade + 35 × distância`.

Os valores são fictícios, em centavos de real, e a distância é informada em quilômetros.
Quantidade e distância devem ser positivas; modalidades desconhecidas são rejeitadas.
Os testes de frete funcionam sem banco de dados, estados, eventos ou interface de terminal.
Essas funcionalidades serão integradas nas próximas etapas.

## Verificações

Requisito: Python 3.11 ou superior.

```bash
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m unittest discover -v
```

O GitHub Actions executa o Ruff e os testes nos pull requests e na branch `main`.

## Documentação

- [Contexto e escopo](docs/1-contexto.md).
- [Padrões GoF e andamento das implementações](docs/6-gof.md).
- [Strategy no cálculo de frete](docs/padroes/strategy.md).
- [Divisão do código e da documentação entre os quatro integrantes](docs/divisao-do-grupo.md).

Os documentos de arquitetura, qualidade, SOLID, Clean Code, observabilidade e os ADRs
serão acrescentados pelos responsáveis junto às próximas entregas. A conclusão e as
referências finais serão revisadas após a integração.
