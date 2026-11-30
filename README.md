# RotaPedidos

## O que é o sistema

O RotaPedidos é um sistema de gestão de pedidos e expedição para pequenas operações
logísticas, desenvolvido para a disciplina de Padrões e Arquitetura de Software.
A aplicação funciona pelo terminal (CLI), em Python, e armazena os dados localmente em SQLite.

O sistema permite:

- Repor e consultar estoque por código de produto (SKU).
- Criar pedidos com um SKU e uma quantidade, reservando o estoque disponível.
- Calcular frete econômico ou expresso a partir da quantidade e da distância.
- Despachar, entregar e cancelar pedidos, respeitando as transições permitidas.
- Devolver o estoque ao cancelar um pedido pendente.
- Consultar pedidos, histórico de alterações e notificações internas.
- Verificar a integridade do banco e emitir logs dos comandos em JSON.

A arquitetura é um monolito em camadas, com portas para os contratos da aplicação.
São utilizados os padrões **Strategy** no cálculo de frete, **State** no ciclo de vida
dos pedidos e **Observer** na auditoria e nas notificações.
Pagamentos, integração com transportadoras, envio real de e-mail, autenticação e
interface web ficam fora do escopo.

## Integrantes

- Eduardo de Almeida Freitas
- Guilherme Henrique Alves Santos
- Matheus Chagas Batista
- Rafael Cespedes Rodrigues
- Thiago Mauri Gonzalez

## Como instalar

É necessário ter **Python 3.11 ou superior**, com `pip` e `venv` disponíveis.
Para clonar o repositório, também é necessário ter Git.
O sistema utiliza apenas a biblioteca padrão do Python, incluindo SQLite;
o arquivo `requirements-dev.txt` contém o Ruff para desenvolvimento.

Clone o repositório e entre na pasta do projeto:

```sh
git clone https://github.com/DuhFr3itas/rota-pedidos.git
cd rota-pedidos
```

Crie um ambiente virtual:

```sh
python -m venv .venv
```

Ative o ambiente conforme o seu sistema:

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux ou macOS (bash/zsh):**

```sh
source .venv/bin/activate
```

Para executar as verificações de desenvolvimento, instale o Ruff no ambiente ativo:

```sh
python -m pip install -r requirements-dev.txt
```

## Como rodar

Execute os comandos a partir da raiz do projeto, com o ambiente virtual ativo.
Inicialize o banco antes das demais operações:

```sh
python -m app init
```

Esse comando cria as tabelas no arquivo `orders.db`, na pasta atual.
Os dados são preservados entre execuções. Para consultar os comandos disponíveis:

```sh
python -m app --help
```

### Exemplo de uso

Adicione 10 unidades ao estoque e crie um pedido de 2 unidades com frete econômico
para uma distância de 15 km:

```sh
python -m app stock CAMISETA 10
python -m app inventory
python -m app create CAMISETA 2 economy 15
python -m app orders
```

O comando `create` retorna o pedido em JSON, incluindo seu `id` e o frete em centavos
de real. A quantidade e a distância devem ser números inteiros positivos;
as modalidades aceitas são `economy` e `express`. As fórmulas fictícias são:

- Econômico: `500 + 100 × quantidade + 15 × distância`.
- Expresso: `1200 + 200 × quantidade + 35 × distância`.

Use o `id` retornado para despachar, entregar e consultar o histórico.
O exemplo abaixo considera um pedido de ID `1`:

```sh
python -m app dispatch 1
python -m app deliver 1
python -m app history 1
python -m app health
```

Para cancelar um pedido ainda pendente, execute `python -m app cancel ID`, substituindo
`ID` pelo identificador do pedido. O estoque reservado será devolvido.
Pedidos entregues ou cancelados não aceitam novas transições.

Para usar outro arquivo de banco, informe `--db` **antes do subcomando** e repita
a opção nas operações seguintes:

```sh
python -m app --db exemplo.db init
python -m app --db exemplo.db stock CAMISETA 10
```

Os resultados são escritos em JSON na saída padrão (`stdout`); os logs e erros vão
para a saída de diagnóstico (`stderr`).

## Verificações

Com as dependências de desenvolvimento instaladas, execute:

```sh
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -v
```

O [workflow de CI](.github/workflows/ci.yml) executa Ruff e testes nos pull requests
para `main` e nos pushes nessa branch.

## Mapa da documentação

### Documentação principal

| Documento | Conteúdo |
| --- | --- |
| [1. Contexto](docs/1-contexto.md) | Problema, público e escopo |
| [2. Atributos de qualidade](docs/2-qualidade.md) | Confiabilidade, manutenibilidade e desempenho |
| [3. Arquitetura](docs/3-arquitetura.md) | Camadas, portas, alternativas e diagramas C4 e de sequência |
| [4. SOLID](docs/4-solid.md) | Aplicação dos cinco princípios com evidências no código |
| [5. Clean Code](docs/5-clean-code.md) | Organização, tratamento de erros, Ruff e testes |
| [6. Padrões GoF](docs/6-gof.md) | Visão geral dos padrões comportamentais |
| [7. Padrão transversal](docs/7-transversal.md) | Observabilidade, logs e verificação de integridade |
| [8. Conclusão](docs/8-conclusao.md) | Avaliação do projeto, limitações e referências |

### Padrões de projeto

- [Strategy — cálculo de frete](docs/padroes/strategy.md)
- [State — ciclo de vida dos pedidos](docs/padroes/state.md)
- [Observer — auditoria e notificações](docs/padroes/observer.md)

### Decisões arquiteturais (ADRs)

- [ADR-0001 — Monolito em camadas](adrs/0001-monolito.md)
- [ADR-0002 — SQLite e transações](adrs/0002-dados.md)
- [ADR-0003 — Separação de camadas e portas](adrs/0003-organizacao.md)
- [ADR-0004 — Execução local via CLI](adrs/0004-implantacao.md)
- [ADR-0005 — Eventos internos síncronos](adrs/0005-eventos.md)

### Diagramas e código

- **Diagramas Mermaid:** [contexto](diagrams/c4-contexto.mmd),
  [contêineres](diagrams/c4-containeres.mmd), [componentes](diagrams/c4-componentes.mmd),
  [organização interna](diagrams/organizacao-interna.mmd),
  [sequência de criação de pedido](diagrams/sequencia.mmd),
  [Strategy](diagrams/strategy.mmd), [State](diagrams/state.mmd) e
  [Observer](diagrams/observer.mmd).
- **Código-fonte:** [interface de terminal](app/cli.py), [composição](app/bootstrap.py),
  [aplicação](app/application/), [domínio](app/domain/) e
  [infraestrutura](app/infrastructure/).
- **Testes automatizados:** [tests/](tests/).
