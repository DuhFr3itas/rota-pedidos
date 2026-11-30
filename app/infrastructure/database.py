import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from app.domain.models import BusinessError, Order, OrderEvent

SCHEMA = """
CREATE TABLE IF NOT EXISTS inventory (
    sku TEXT PRIMARY KEY, quantity INTEGER NOT NULL CHECK(quantity >= 0)
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, sku TEXT NOT NULL REFERENCES inventory(sku),
    quantity INTEGER NOT NULL CHECK(quantity > 0), shipping TEXT NOT NULL,
    freight_cents INTEGER NOT NULL CHECK(freight_cents >= 0),
    status TEXT NOT NULL CHECK(status IN ('PENDING','DISPATCHED','DELIVERED','CANCELLED'))
);
CREATE TABLE IF NOT EXISTS audit (
    id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id),
    status TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id),
    message TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class SQLiteStore:
    def __init__(self, path: str):
        self.connection = sqlite3.connect(path, timeout=5, isolation_level=None)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")

    def initialize(self) -> None:
        self.connection.executescript(SCHEMA)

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

    def close(self) -> None:
        self.connection.close()

    def add_stock(self, sku: str, quantity: int) -> None:
        if not sku.strip() or quantity <= 0:
            raise BusinessError("SKU e quantidade positiva são obrigatórios.")
        self.connection.execute(
            "INSERT INTO inventory VALUES (?, ?) ON CONFLICT(sku) DO UPDATE "
            "SET quantity = quantity + excluded.quantity",
            (sku, quantity),
        )

    def reserve(self, sku: str, quantity: int) -> None:
        if quantity <= 0:
            raise BusinessError("Quantidade deve ser positiva.")
        cursor = self.connection.execute(
            "UPDATE inventory SET quantity = quantity - ? WHERE sku = ? AND quantity >= ?",
            (quantity, sku, quantity),
        )
        if cursor.rowcount != 1:
            raise BusinessError("Estoque insuficiente ou produto inexistente.")

    def restore(self, sku: str, quantity: int) -> None:
        if quantity <= 0:
            raise BusinessError("Quantidade deve ser positiva.")
        cursor = self.connection.execute(
            "UPDATE inventory SET quantity = quantity + ? WHERE sku = ?", (quantity, sku)
        )
        if cursor.rowcount != 1:
            raise BusinessError("Produto inexistente.")

    def create(self, sku: str, quantity: int, mode: str, freight: int) -> Order:
        cursor = self.connection.execute(
            "INSERT INTO orders(sku, quantity, shipping, freight_cents, status) "
            "VALUES (?, ?, ?, ?, 'PENDING')",
            (sku, quantity, mode, freight),
        )
        return self.get(cursor.lastrowid)

    def get(self, order_id: int) -> Order:
        row = self.connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if row is None:
            raise BusinessError(f"Pedido {order_id} não encontrado.")
        return Order(**dict(row))

    def update_status(self, order_id: int, status: str) -> Order:
        self.connection.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        return self.get(order_id)

    def audit(self, event: OrderEvent) -> None:
        self.connection.execute(
            "INSERT INTO audit(order_id, status) VALUES (?, ?)", (event.order_id, event.status)
        )

    def notify(self, event: OrderEvent) -> None:
        self.connection.execute(
            "INSERT INTO notifications(order_id, message) VALUES (?, ?)",
            (event.order_id, f"Pedido {event.order_id}: {event.status}"),
        )

    def list_stock(self) -> list[dict]:
        rows = self.connection.execute("SELECT * FROM inventory ORDER BY sku")
        return [dict(row) for row in rows]

    def list_orders(self) -> list[dict]:
        return [dict(row) for row in self.connection.execute("SELECT * FROM orders ORDER BY id")]

    def history(self, order_id: int) -> dict:
        self.get(order_id)
        audit = self.connection.execute(
            "SELECT * FROM audit WHERE order_id = ? ORDER BY id", (order_id,)
        )
        notifications = self.connection.execute(
            "SELECT * FROM notifications WHERE order_id = ? ORDER BY id", (order_id,)
        )
        return {"audit": list(map(dict, audit)), "notifications": list(map(dict, notifications))}

    def health(self) -> bool:
        tables = self.connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        expected = {"inventory", "orders", "audit", "notifications"}
        return expected.issubset(row[0] for row in tables) and (
            self.connection.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        )
