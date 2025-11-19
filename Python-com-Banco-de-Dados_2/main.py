from db import Database
from datetime import datetime
import sys

DB_PATH = "database.db"
db = Database(DB_PATH)


def input_non_empty(prompt: str) -> str:
    while True:
        s = input(prompt).strip()
        if s:
            return s
        print("Entrada não pode ser vazia. Tente novamente.")


def ler_float(prompt: str) -> float:
    while True:
        s = input(prompt).strip().replace(',', '.')
        try:
            return float(s)
        except ValueError:
            print("Valor inválido. Digite um número (ex: 49.90).")


def ler_data(prompt: str, default_today=True) -> str:
    """
    Lê uma data no formato YYYY-MM-DD. Se vazio e default_today True -> usa hoje.
    """
    while True:
        s = input(prompt).strip()
        if s == "" and default_today:
            return datetime.today().strftime("%Y-%m-%d")
        try:
            # validação rápida
            dt = datetime.strptime(s, "%Y-%m-%d")
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            print("Formato de data inválido. Use YYYY-MM-DD (ex: 2025-11-19).")


# ----------------- Menus de Clientes -----------------
def criar_cliente():
    print("\n== Criar Cliente ==")
    nome = input_non_empty("Nome: ")
    email = input("Email (opcional): ").strip()
    telefone = input("Telefone (opcional): ").strip()
    cliente_id = db.criar_cliente(nome, email, telefone)
    print(f"Cliente criado com id = {cliente_id}")


def listar_clientes():
    print("\n== Lista de Clientes ==")
    rows = db.listar_clientes()
    if not rows:
        print("Nenhum cliente cadastrado.")
        return
    for r in rows:
        print(f"[{r[0]}] {r[1]} — email: {r[2] or '-'} — tel: {r[3] or '-'}")


def editar_cliente():
    print("\n== Editar Cliente ==")
    listar_clientes()
    try:
        cid = int(input("ID do cliente a editar: ").strip())
    except ValueError:
        print("ID inválido.")
        return
    cliente = db.obter_cliente(cid)
    if not cliente:
        print("Cliente não encontrado.")
        return
    print("Pressione Enter para manter o valor atual.")
    nome = input(f"Nome [{cliente[1]}]: ").strip() or cliente[1]
    email = input(f"Email [{cliente[2] or ''}]: ").strip() or cliente[2]
    telefone = input(f"Telefone [{cliente[3] or ''}]: ").strip() or cliente[3]
    ok = db.atualizar_cliente(cid, nome, email, telefone)
    print("Atualizado." if ok else "Falha ao atualizar.")


def deletar_cliente():
    print("\n== Deletar Cliente ==")
    listar_clientes()
    try:
        cid = int(input("ID do cliente a deletar: ").strip())
    except ValueError:
        print("ID inválido.")
        return
    confirm = input(f"Confirma exclusão do cliente {cid}? (s/N): ").strip().lower()
    if confirm == 's':
        ok = db.deletar_cliente(cid)
        print("Deletado." if ok else "Cliente não encontrado / não removido.")
    else:
        print("Operação cancelada.")


# ----------------- Menus de Pedidos -----------------
def criar_pedido():
    print("\n== Criar Pedido ==")
    listar_clientes()
    try:
        cliente_id = int(input("ID do cliente: ").strip())
    except ValueError:
        print("ID inválido.")
        return
    if not db.obter_cliente(cliente_id):
        print("Cliente não encontrado.")
        return
    produto = input_non_empty("Produto: ")
    valor = ler_float("Valor (ex: 49.90): ")
    data = ler_data("Data (YYYY-MM-DD) [Enter = hoje]: ")
    pedido_id = db.criar_pedido(cliente_id, produto, valor, data)
    print(f"Pedido criado com id = {pedido_id}")


def listar_pedidos():
    print("\n== Lista de Pedidos (com informações do cliente) ==")
    rows = db.listar_pedidos_com_clientes()
    if not rows:
        print("Nenhum pedido cadastrado.")
        return
    for r in rows:
        pid, produto, valor, data, cid, nome, email, telefone = r
        print(f"[{pid}] {produto} — R$ {valor:.2f} — {data} — Cliente [{cid}] {nome} ({email or '-'}, {telefone or '-'})")


def editar_pedido():
    print("\n== Editar Pedido ==")
    listar_pedidos()
    try:
        pid = int(input("ID do pedido a editar: ").strip())
    except ValueError:
        print("ID inválido.")
        return
    pedido = db.obter_pedido(pid)
    if not pedido:
        print("Pedido não encontrado.")
        return
    # pedido = (id, cliente_id, produto, valor, data)
    print("Pressione Enter para manter o valor atual.")
    cliente_id = input(f"Cliente ID [{pedido[1]}]: ").strip()
    cliente_id = int(cliente_id) if cliente_id else pedido[1]
    if not db.obter_cliente(cliente_id):
        print("Cliente destino não existe.")
        return
    produto = input(f"Produto [{pedido[2]}]: ").strip() or pedido[2]
    valor_input = input(f"Valor [{pedido[3]}]: ").strip()
    valor = float(valor_input.replace(',', '.')) if valor_input else pedido[3]
    data = input(f"Data [{pedido[4]}]: ").strip() or pedido[4]
    ok = db.atualizar_pedido(pid, cliente_id, produto, valor, data)
    print("Atualizado." if ok else "Falha ao atualizar.")


def deletar_pedido():
    print("\n== Deletar Pedido ==")
    listar_pedidos()
    try:
        pid = int(input("ID do pedido a deletar: ").strip())
    except ValueError:
        print("ID inválido.")
        return
    confirm = input(f"Confirma exclusão do pedido {pid}? (s/N): ").strip().lower()
    if confirm == 's':
        ok = db.deletar_pedido(pid)
        print("Deletado." if ok else "Pedido não encontrado / não removido.")
    else:
        print("Operação cancelada.")


def listar_pedidos_por_cliente():
    print("\n== Pedidos por Cliente ==")
    listar_clientes()
    try:
        cid = int(input("ID do cliente: ").strip())
    except ValueError:
        print("ID inválido.")
        return
    if not db.obter_cliente(cid):
        print("Cliente não encontrado.")
        return
    pedidos = db.listar_pedidos_por_cliente(cid)
    if not pedidos:
        print("Este cliente não tem pedidos.")
        return
    for p in pedidos:
        print(f"[{p[0]}] {p[1]} — R$ {p[2]:.2f} — {p[3]}")


# ----------------- Menu Principal -----------------
def menu_clientes():
    while True:
        print("\n--- Menu Clientes ---")
        print("1. Criar cliente")
        print("2. Listar clientes")
        print("3. Editar cliente")
        print("4. Deletar cliente")
        print("0. Voltar")
        op = input("Escolha: ").strip()
        if op == '1':
            criar_cliente()
        elif op == '2':
            listar_clientes()
        elif op == '3':
            editar_cliente()
        elif op == '4':
            deletar_cliente()
        elif op == '0':
            return
        else:
            print("Opção inválida.")


def menu_pedidos():
    while True:
        print("\n--- Menu Pedidos ---")
        print("1. Criar pedido")
        print("2. Listar pedidos (com cliente)")
        print("3. Editar pedido")
        print("4. Deletar pedido")
        print("5. Listar pedidos por cliente")
        print("0. Voltar")
        op = input("Escolha: ").strip()
        if op == '1':
            criar_pedido()
        elif op == '2':
            listar_pedidos()
        elif op == '3':
            editar_pedido()
        elif op == '4':
            deletar_pedido()
        elif op == '5':
            listar_pedidos_por_cliente()
        elif op == '0':
            return
        else:
            print("Opção inválida.")


def main_menu():
    print("=== Sistema de Cadastro — Terminal ===")
    while True:
        print("\nMenu Principal:")
        print("1. Clientes")
        print("2. Pedidos")
        print("0. Sair")
        op = input("Escolha: ").strip()
        if op == '1':
            menu_clientes()
        elif op == '2':
            menu_pedidos()
        elif op == '0':
            print("Saindo... Até mais!")
            sys.exit(0)
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nEncerrado pelo usuário. Até mais!")