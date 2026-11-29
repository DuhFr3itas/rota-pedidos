# RotaPedidos

Projeto de gestão de pedidos e expedição para a disciplina de Padrões e Arquitetura de Software.

## Verificações

Requisito: Python 3.11 ou superior.

```bash
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m unittest discover -v
```

O GitHub Actions executa o Ruff nos pull requests e na branch `main`. Os testes também serão executados quando houver arquivos `test_*.py` na pasta `tests/`. O código e os testes do projeto serão adicionados nos próximos PRs.
