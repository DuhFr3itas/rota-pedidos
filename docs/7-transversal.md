# 7. Padrão transversal — observabilidade (cap. 18.5)

A operação precisa identificar comandos que falharam e acompanhar sua duração sem misturar diagnóstico com os resultados da CLI. `log` gera JSON no stderr com evento, comando, status e duração em milissegundos; a saída de negócio fica em stdout. Em erros esperados o processo retorna 1. O comando `health` usa `PRAGMA quick_check` para verificar a consistência estrutural do banco e retorna código não zero se houver erro.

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

<!-- evidencia:app/infrastructure/database.py:SQLiteStore.health -->
[app/infrastructure/database.py:125–130](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/infrastructure/database.py#L125-L130)

```python
    def health(self) -> bool:
        tables = self.connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        expected = {"inventory", "orders", "audit", "notifications"}
        return expected.issubset(row[0] for row in tables) and (
            self.connection.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        )
```
<!-- /evidencia -->

Exemplo de formato do log (valor ilustrativo):

```json
{"event":"command_finished","command":"create","status":"ok","duration_ms":2.5}
```

Para verificar:

```bash
python -m app health
python -m app create SKU-INEXISTENTE 1 economy 10
```

O segundo comando, em banco inicializado, deve retornar erro e status `error` no log. Não há métricas agregadas, tracing distribuído, alertas automáticos ou servidor de health check. O histórico do domínio (Observer) é complementar e não substitui logs operacionais.
