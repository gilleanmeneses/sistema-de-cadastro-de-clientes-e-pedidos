import sqlite3
from contextlib import closing
from typing import Optional, List, Tuple, Dict, Any


class Database:
    def __init__(self, path: str = "database.db"):
        self.path = path
        self._ensure_tables()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _ensure_tables(self):
        with closing(self._connect()) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    email TEXT,
                    telefone TEXT
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS pedidos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cliente_id INTEGER NOT NULL,
                    produto TEXT NOT NULL,
                    valor REAL NOT NULL,
                    data TEXT NOT NULL,
                    FOREIGN KEY(cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
                );
            """)
            conn.commit()

    # ----------------- Clientes CRUD -----------------
    def criar_cliente(self, nome: str, email: Optional[str], telefone: Optional[str]) -> int:
        with closing(self._connect()) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO clientes (nome, email, telefone) VALUES (?, ?, ?)",
                (nome.strip(), email.strip() if email else None, telefone.strip() if telefone else None)
            )
            conn.commit()
            return cur.lastrowid

    def listar_clientes(self) -> List[Tuple]:
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, nome, email, telefone FROM clientes ORDER BY id;")
            return cur.fetchall()

    def obter_cliente(self, cliente_id: int) -> Optional[Tuple]:
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, nome, email, telefone FROM clientes WHERE id = ?", (cliente_id,))
            return cur.fetchone()

    def atualizar_cliente(self, cliente_id: int, nome: str, email: Optional[str], telefone: Optional[str]) -> bool:
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE clientes SET nome = ?, email = ?, telefone = ? WHERE id = ?",
                (nome.strip(), email.strip() if email else None, telefone.strip() if telefone else None, cliente_id)
            )
            conn.commit()
            return cur.rowcount > 0

    def deletar_cliente(self, cliente_id: int) -> bool:
        with closing(self._connect()) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()
            cur.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
            conn.commit()
            return cur.rowcount > 0

    # ----------------- Pedidos CRUD -----------------
    def criar_pedido(self, cliente_id: int, produto: str, valor: float, data: str) -> int:
        with closing(self._connect()) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO pedidos (cliente_id, produto, valor, data) VALUES (?, ?, ?, ?)",
                (cliente_id, produto.strip(), float(valor), data.strip())
            )
            conn.commit()
            return cur.lastrowid

    def listar_pedidos(self) -> List[Tuple]:
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, cliente_id, produto, valor, data FROM pedidos ORDER BY id;")
            return cur.fetchall()

    def obter_pedido(self, pedido_id: int) -> Optional[Tuple]:
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, cliente_id, produto, valor, data FROM pedidos WHERE id = ?", (pedido_id,))
            return cur.fetchone()

    def atualizar_pedido(self, pedido_id: int, cliente_id: int, produto: str, valor: float, data: str) -> bool:
        with closing(self._connect()) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()
            cur.execute(
                "UPDATE pedidos SET cliente_id = ?, produto = ?, valor = ?, data = ? WHERE id = ?",
                (cliente_id, produto.strip(), float(valor), data.strip(), pedido_id)
            )
            conn.commit()
            return cur.rowcount > 0

    def deletar_pedido(self, pedido_id: int) -> bool:
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM pedidos WHERE id = ?", (pedido_id,))
            conn.commit()
            return cur.rowcount > 0

    # ----------------- Consultas Relacionadas -----------------
    def listar_pedidos_com_clientes(self) -> List[Tuple]:
        """
        Retorna lista de pedidos com dados do cliente (JOIN).
        Cada tupla: (pedido_id, produto, valor, data, cliente_id, cliente_nome, cliente_email, cliente_telefone)
        """
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT 
                    p.id, p.produto, p.valor, p.data, 
                    c.id AS cliente_id, c.nome, c.email, c.telefone
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                ORDER BY p.id;
            """)
            return cur.fetchall()

    def listar_pedidos_por_cliente(self, cliente_id: int) -> List[Tuple]:
        with closing(self._connect()) as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, produto, valor, data FROM pedidos
                WHERE cliente_id = ?
                ORDER BY id;
            """, (cliente_id,))
            return cur.fetchall()