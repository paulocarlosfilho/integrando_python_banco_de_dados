import os
import sys
import time
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, ForeignKey, select, insert, delete, func
import logging

# ============== Logging Configuration ==============
logging.disable(logging.INFO)
logging.getLogger().setLevel(logging.WARNING)
for handler in list(logging.getLogger().handlers):
    logging.getLogger().removeHandler(handler)
logging.getLogger().addHandler(logging.NullHandler())

sqlalchemy_logger = logging.getLogger('sqlalchemy')
sqlalchemy_logger.setLevel(logging.WARNING)
sqlalchemy_logger.propagate = False
for handler in list(sqlalchemy_logger.handlers):
    sqlalchemy_logger.removeHandler(handler)

engine_logger = logging.getLogger('sqlalchemy.engine')
engine_logger.setLevel(logging.WARNING)
engine_logger.propagate = False
for handler in list(engine_logger.handlers):
    engine_logger.removeHandler(handler)

# Conexão com o Banco de Dados
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/mydatabase")
engine = create_engine(DATABASE_URL, echo=False) # echo=False para não poluir o terminal interativo

# Definição de metadados
metadata = MetaData()

# Definição da tabela 'users' usando Core
users_table = Table(
    'users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String),
    Column('fullname', String)
)

# Definição da tabela 'addresses' usando Core
addresses_table = Table(
    'addresses', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('email_address', String, nullable=False),
    Column('user_id', Integer, ForeignKey('users.id'), nullable=False)
)

def create_tables():
    print("\n--- Criando/Atualizando tabelas no banco de dados ---")
    metadata.create_all(engine)
    print("Tabelas criadas/atualizadas com sucesso usando SQLAlchemy Core!")

def insert_initial_data():
    print("\n--- Inserindo dados iniciais usando SQLAlchemy Core ---")
    with engine.connect() as connection:
        # Deletar todos os endereços e usuários existentes para garantir um estado limpo
        connection.execute(delete(addresses_table))
        connection.execute(delete(users_table))
        connection.commit()

        # Inserir usuários
        ins_users = insert(users_table).values(
            [
                {"name": "spongebob", "fullname": "Spongebob Squarepants"},
                {"name": "sandy", "fullname": "Sandy Cheeks"},
                {"name": "patrick", "fullname": "Patrick Star"},
                {"name": "juliana", "fullname": "Juliana Moraes"},
            ]
        )
        result_users = connection.execute(ins_users)
        connection.commit()
        print(f"Usuários inseridos.")

        # Inserir endereços
        ins_addresses = insert(addresses_table).values(
            [
                {"user_id": 1, "email_address": "spongebob@sqlalchemy.org"},
                {"user_id": 2, "email_address": "sandy@sqlalchemy.org"},
                {"user_id": 3, "email_address": "patrick@sqlalchemy.org"},
                {"user_id": 2, "email_address": "sandy_cheeks@sqlalchemy.org"},
                {"user_id": 4, "email_address": "juliana@sqlalchemy.org"},
            ]
        )
        result_addresses = connection.execute(ins_addresses)
        connection.commit()
        print(f"Endereços inseridos.")

    print("\nUsuários e endereços adicionados com sucesso usando Core!")

def select_all_users():
    print("\n--- Consultando TODOS os usuários usando SQLAlchemy Core ---")
    with engine.connect() as connection:
        stmt = select(users_table)
        for row in connection.execute(stmt):
            print(row)

def select_users_in_names():
    print("\n--- Consultando usuários com nomes específicos (juliana, sandy) usando Core ---")
    with engine.connect() as connection:
        stmt = select(users_table).where(users_table.c.name.in_(["juliana", "sandy"]))
        for row in connection.execute(stmt):
            print(row)

    print("\n--- Consultando endereços para user_id 2 usando Core ---")
    with engine.connect() as connection:
        stmt_address = select(addresses_table).where(addresses_table.c.user_id.in_([2]))
        for row in connection.execute(stmt_address):
            print(row)

def order_by_desc_users():
    print("\n--- Consultando usuários ordenados por nome DESC usando Core ---")
    with engine.connect() as connection:
        stmt = select(users_table).order_by(users_table.c.name.desc())
        for row in connection.execute(stmt):
            print(row)

def perform_joins():
    print("\n--- Exemplo de JOINs usando SQLAlchemy Core ---")

    # --- INNER JOIN ---
    # Retorna apenas as linhas onde há correspondência em ambas as tabelas.
    print("\n--- INNER JOIN: Usuários e seus endereços usando Core ---")
    with engine.connect() as connection:
        stmt = select(users_table, addresses_table).join(addresses_table, users_table.c.id == addresses_table.c.user_id)
        for row in connection.execute(stmt):
            print(f"User: {row.name}, Address: {row.email_address}")

    # --- LEFT JOIN (ou LEFT OUTER JOIN) ---
    # Retorna todas as linhas da tabela da esquerda e as correspondências da tabela da direita.
    # Se não houver correspondência na direita, os valores serão NULL.
    print("\n--- LEFT JOIN: Usuários e seus endereços (incluindo usuários sem endereço) usando Core ---")
    with engine.connect() as connection:
        stmt = select(users_table, addresses_table).outerjoin(addresses_table, users_table.c.id == addresses_table.c.user_id)
        for row in connection.execute(stmt):
            print(f"User: {row.name}, Address: {row.email_address if row.email_address else 'N/A'}")

    # --- RIGHT JOIN (simulado com LEFT JOIN invertido) ---
    # Retorna todas as linhas da tabela da direita e as correspondências da tabela da esquerda.
    # Se não houver correspondência na esquerda, os valores serão NULL.
    print("\n--- RIGHT JOIN: Endereços e seus usuários (incluindo endereços sem usuário) usando Core ---")
    with engine.connect() as connection:
        stmt = select(addresses_table, users_table).outerjoin(users_table, addresses_table.c.user_id == users_table.c.id)
        for row in connection.execute(stmt):
            print(f"Address: {row.email_address}, User: {row.name if row.name else 'N/A'}")

    # --- FULL OUTER JOIN ---
    # Retorna todas as linhas de ambas as tabelas, com NULLs onde não há correspondência.
    print("\n--- FULL OUTER JOIN: Usuários e Endereços (todas as correspondências e não correspondências) usando Core ---")
    with engine.connect() as connection:
        # Seleciona todos os usuários com seus endereços (LEFT JOIN)
        left_join_stmt = select(
            users_table.c.name.label('user_name'),
            addresses_table.c.email_address.label('address_email')
        ).outerjoin(addresses_table, users_table.c.id == addresses_table.c.user_id)

        # Seleciona todos os endereços com seus usuários (RIGHT JOIN)
        right_join_stmt = select(
            users_table.c.name.label('user_name'),
            addresses_table.c.email_address.label('address_email')
        ).outerjoin(users_table, addresses_table.c.user_id == users_table.c.id)

        print("\n--- Simulação de FULL OUTER JOIN (combinando LEFT e RIGHT JOINs) ---")
        print("Resultados do LEFT JOIN:")
        for row in connection.execute(left_join_stmt):
            print(f"User: {row.user_name if row.user_name else 'N/A'}, Address: {row.address_email if row.address_email else 'N/A'}")

        print("\nResultados do RIGHT JOIN:")
        for row in connection.execute(right_join_stmt):
            print(f"User: {row.user_name if row.user_name else 'N/A'}, Address: {row.address_email if row.address_email else 'N/A'}")

def main_menu():
    create_tables()
    while True:
        print("\n==============================================")
        print("  MENU DE OPERAÇÕES SQLAlchemy Core (PostgreSQL)")
        print("==============================================")
        print("1. Inserir Dados Iniciais")
        print("2. Consultar Todos os Usuários")
        print("3. Consultar Usuários por Nome (Juliana, Sandy)")
        print("4. Consultar Usuários Ordenados por Nome DESC")
def perform_joins():
    print("\n--- Exemplo de JOINs usando SQLAlchemy Core ---")

    # --- INNER JOIN ---
    # Retorna apenas as linhas onde há correspondência em ambas as tabelas.
    print("\n--- INNER JOIN: Usuários e seus endereços usando Core ---")
    with engine.connect() as connection:
        stmt = select(users_table, addresses_table).join(addresses_table, users_table.c.id == addresses_table.c.user_id)
        for row in connection.execute(stmt):
            print(f"User: {row.name}, Address: {row.email_address}")

    # --- LEFT JOIN (ou LEFT OUTER JOIN) ---
    # Retorna todas as linhas da tabela da esquerda e as correspondências da tabela da direita.
    # Se não houver correspondência na direita, os valores serão NULL.
    print("\n--- LEFT JOIN: Usuários e seus endereços (incluindo usuários sem endereço) usando Core ---")
    with engine.connect() as connection:
        stmt = select(users_table, addresses_table).outerjoin(addresses_table, users_table.c.id == addresses_table.c.user_id)
        for row in connection.execute(stmt):
            print(f"User: {row.name}, Address: {row.email_address if row.email_address else 'N/A'}")

    # --- RIGHT JOIN (simulado com LEFT JOIN invertido) ---
    # Retorna todas as linhas da tabela da direita e as correspondências da tabela da esquerda.
    # Se não houver correspondência na esquerda, os valores serão NULL.
    print("\n--- RIGHT JOIN: Endereços e seus usuários (incluindo endereços sem usuário) usando Core ---")
    with engine.connect() as connection:
        stmt = select(addresses_table, users_table).outerjoin(users_table, addresses_table.c.user_id == users_table.c.id)
        for row in connection.execute(stmt):
            print(f"Address: {row.email_address}, User: {row.name if row.name else 'N/A'}")

    # --- FULL OUTER JOIN ---
    # Retorna todas as linhas de ambas as tabelas, com NULLs onde não há correspondência.
    print("\n--- FULL OUTER JOIN: Usuários e Endereços (todas as correspondências e não correspondências) usando Core ---")
    with engine.connect() as connection:
        # Seleciona todos os usuários com seus endereços (LEFT JOIN)
        left_join_stmt = select(
            users_table.c.name.label('user_name'),
            addresses_table.c.email_address.label('address_email')
        ).outerjoin(addresses_table, users_table.c.id == addresses_table.c.user_id)

        # Seleciona todos os endereços com seus usuários (RIGHT JOIN)
        right_join_stmt = select(
            users_table.c.name.label('user_name'),
            addresses_table.c.email_address.label('address_email')
        ).outerjoin(users_table, addresses_table.c.user_id == users_table.c.id)

        print("\n--- Simulação de FULL OUTER JOIN (combinando LEFT e RIGHT JOINs) ---")
        print("Resultados do LEFT JOIN:")
        for row in connection.execute(left_join_stmt):
            print(f"User: {row.user_name if row.user_name else 'N/A'}, Address: {row.address_email if row.address_email else 'N/A'}")

        print("\nResultados do RIGHT JOIN:")
        for row in connection.execute(right_join_stmt):
            print(f"User: {row.user_name if row.user_name else 'N/A'}, Address: {row.address_email if row.address_email else 'N/A'}")

def update_user():
    print("\n--- Atualizando um usuário existente ---")
    try:
        user_id = int(input("Digite o ID do usuário a ser atualizado: "))
    except ValueError:
        print("ID inválido. Por favor, digite um número.")
        return

    new_name = input("Digite o NOVO nome do usuário (deixe em branco para não alterar): ")
    new_fullname = input("Digite o NOVO nome completo do usuário (deixe em branco para não alterar): ")

    if not new_name and not new_fullname:
        print("Nenhum dado para atualizar. Operação cancelada.")
        return

    with engine.connect() as connection:
        # Verificar se o usuário existe
        s = select(users_table).where(users_table.c.id == user_id)
        existing_user = connection.execute(s).fetchone()

        if not existing_user:
            print(f"Usuário com ID {user_id} não encontrado.")
            return

        update_values = {}
        if new_name:
            update_values['name'] = new_name
        if new_fullname:
            update_values['fullname'] = new_fullname

        if update_values:
            from sqlalchemy import update
            stmt = update(users_table).where(users_table.c.id == user_id).values(**update_values)
            connection.execute(stmt)
            connection.commit()
            print(f"Usuário com ID {user_id} atualizado com sucesso!")
        else:
            print("Nenhum campo válido para atualização fornecido.")

def delete_user():
    print("\n--- Deletando um usuário existente ---")
    try:
        user_id = int(input("Digite o ID do usuário a ser deletado: "))
    except ValueError:
        print("ID inválido. Por favor, digite um número.")
        return

    with engine.connect() as connection:
        # Verificar se o usuário existe
        s = select(users_table).where(users_table.c.id == user_id)
        existing_user = connection.execute(s).fetchone()

        if not existing_user:
            print(f"Usuário com ID {user_id} não encontrado.")
            return

        # Deletar endereços associados primeiro (se houver, devido à FK)
        del_addresses_stmt = delete(addresses_table).where(addresses_table.c.user_id == user_id)
        connection.execute(del_addresses_stmt)

        # Deletar o usuário
        del_user_stmt = delete(users_table).where(users_table.c.id == user_id)
        connection.execute(del_user_stmt)
        connection.commit()
        print(f"Usuário com ID {user_id} e seus endereços associados deletados com sucesso!")

def insert_single_user():
    print("\n--- Inserindo um novo usuário ---")
    name = input("Digite o nome do usuário (ex: 'maria'): ")
    fullname = input("Digite o nome completo do usuário (ex: 'Maria da Silva'): ")

    if not name or not fullname:
        print("Nome e nome completo não podem ser vazios. Operação cancelada.")
        return

    with engine.connect() as connection:
        ins = insert(users_table).values(name=name, fullname=fullname)
        result = connection.execute(ins)
        connection.commit()
        print(f"Usuário '{name}' inserido com sucesso! ID: {result.inserted_primary_key[0]}")

def main_menu():
    create_tables()
    while True:
        print("\n==============================================")
        print("  MENU DE OPERAÇÕES SQLAlchemy Core (PostgreSQL)")
        print("==============================================")
        print("1. Inserir Dados Iniciais (Apaga e recria)")
        print("2. Inserir Novo Usuário (Individual)")
        print("3. Atualizar Usuário")
        print("4. Deletar Usuário")
        print("5. Consultar Todos os Usuários")
        print("6. Consultar Usuários por Nome (Juliana, Sandy)")
        print("7. Consultar Usuários Ordenados por Nome DESC")
        print("8. Realizar Operações de JOIN")
        print("0. Sair")
        print("==============================================")

        choice = input("Escolha uma opção: ")

        if choice == '1':
            insert_initial_data()
        elif choice == '2':
            insert_single_user()
        elif choice == '3':
            update_user()
        elif choice == '4':
            delete_user()
        elif choice == '5':
            select_all_users()
        elif choice == '6':
            select_users_in_names()
        elif choice == '7':
            order_by_desc_users()
        elif choice == '8':
            perform_joins()
        elif choice == '0':
            print("Saindo...")
            sys.exit(0)
        else:
            print("Opção inválida. Tente novamente.")
        time.sleep(1) # Pequena pausa para melhor leitura

if __name__ == "__main__":
    main_menu()
