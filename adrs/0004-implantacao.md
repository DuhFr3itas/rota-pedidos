# ADR-0004 — Executar localmente via CLI

**Status:** Aceito; implementação incorporada à `main` nos PRs abaixo.

## Contexto
O operador precisa executar sem servidor externo; a equipe deve conseguir reproduzir o ambiente.

## Decisão
Python 3.11+ e biblioteca padrão; banco configurável por --db; CI em GitHub Actions com Ruff e unittest.

## Alternativas consideradas e descartadas
Docker: dependência extra sem serviço a isolar. Servidor web: rede, autenticação e hospedagem fora do escopo.

## Consequências positivas
Instalação mínima e execução reproduzível; CI automatiza verificações.

## Consequências negativas
Sem interface gráfica ou acesso remoto; runtime precisa estar instalado.

## PR de implementação
<!-- pr:0004 -->[PR #1](https://github.com/DuhFr3itas/rota-pedidos/pull/1) — configuração de qualidade e CI; [PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5) — ponto de entrada e execução local pela CLI.<!-- /pr -->

Registro original da decisão: [PR #3](https://github.com/DuhFr3itas/rota-pedidos/pull/3). Os links acima identificam os PRs que implementaram a decisão.

## Evidência no código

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
