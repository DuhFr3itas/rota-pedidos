import argparse
import json
import sqlite3
import sys
import time
from dataclasses import asdict

from app.application.service import CreateOrder
from app.bootstrap import build_service
from app.domain.models import BusinessError
from app.infrastructure.database import SQLiteStore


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


def execute(args: argparse.Namespace, store: SQLiteStore):
    service = build_service(store)
    match args.command:
        case "init":
            return {"initialized": True}
        case "stock":
            store.add_stock(args.sku, args.quantity)
            return store.list_stock()
        case "create":
            request = CreateOrder(args.sku, args.quantity, args.mode, args.distance_km)
            return asdict(service.create(request))
        case "dispatch" | "deliver" | "cancel":
            return asdict(service.change(args.order_id, args.command))
        case "inventory":
            return store.list_stock()
        case "orders":
            return store.list_orders()
        case "history":
            return store.history(args.order_id)
        case "health":
            if not store.health():
                raise BusinessError("Banco de dados inconsistente.")
            return {"status": "ok"}
        case _:
            raise BusinessError("Comando desconhecido.")


def log(command: str, status: str, started: float) -> None:
    entry = {
        "event": "command_finished",
        "command": command,
        "status": status,
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
    }
    print(json.dumps(entry), file=sys.stderr)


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
