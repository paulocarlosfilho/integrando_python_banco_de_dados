from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import ForeignKey
from sqlalchemy import inspect
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy import select
import random

# ============== Logging Configuration ==============
import logging
# Desativa globalmente mensagens de logging de nível INFO e abaixo
logging.disable(logging.INFO)

# Configure o logger raiz para o nível WARNING e adicione um NullHandler
logging.getLogger().setLevel(logging.WARNING)
for handler in list(logging.getLogger().handlers):
    logging.getLogger().removeHandler(handler)
logging.getLogger().addHandler(logging.NullHandler())

# Configure o logger principal do SQLAlchemy
sqlalchemy_logger = logging.getLogger('sqlalchemy')
sqlalchemy_logger.setLevel(logging.WARNING)
sqlalchemy_logger.propagate = False
for handler in list(sqlalchemy_logger.handlers):
    sqlalchemy_logger.removeHandler(handler)

# ===================================================================

# Configure o logger do SQLAlchemy para o nível WARNING e desative a propagação
engine_logger = logging.getLogger('sqlalchemy.engine')
engine_logger.setLevel(logging.WARNING)
engine_logger.propagate = False # Impede que as mensagens sejam propaguem para o logger raiz

# Remover handlers existentes para evitar duplicação (se houver)
for handler in list(engine_logger.handlers):
    engine_logger.removeHandler(handler)


Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    fullname = Column(String)
    
    address = relationship("Address", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"User(id={self.id}, name={self.name}, fullname={self.fullname})"


class Address(Base):
    __tablename__ = 'addresses'

    id = Column(Integer, primary_key=True, autoincrement=True)
    email_address = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)

    user = relationship("User", back_populates="address")

    def __repr__(self):
        return f"Address(id={self.id}, email_address={self.email_address})"


print(User.__table__)
print(Address.__table__)


# Conexão com o Banco de Dados
engine = create_engine("sqlite:///sqlalchemy_example.db", echo=True)


# Criando as classes como tabelas no banco de dados
Base.metadata.create_all(engine)


# Investiga o esquema do banco de dados
inspetor_engine = inspect(engine)
print(inspetor_engine.has_table("users"))
print(inspetor_engine.get_table_names())
print(inspetor_engine.default_schema_name)


# Criação da sessão
Session = sessionmaker()

# Exemplo de uso com with Session()
with Session(bind=engine) as session:
    # Deletar todos os endereços e usuários existentes para garantir um estado limpo
    session.query(Address).delete()
    session.query(User).delete()
    session.commit()

    # Criando 10 usuários dinamicamente com nomes mais realistas
    first_names = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank", "Grace", "Heidi", "Ivan", "Judy",
                   "Karen", "Liam", "Mia", "Noah", "Olivia", "Peter", "Quinn", "Rachel", "Sam", "Tina",
                   "Uma", "Victor", "Wendy", "Xavier", "Yara", "Zoe", "Arthur", "Beatriz", "Carlos", "Diana",
                   "Eduardo", "Fernanda", "Gustavo", "Helena", "Igor", "Julia", "Kleber", "Laura", "Marcelo", "Natalia"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                  "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
                  "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
                  "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores"]

    users_to_add = []
    for i in range(1, 11):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        user_name = f"{first_name.lower()}{last_name.lower()}{i}" # Para garantir unicidade
        full_name = f"{first_name} {last_name}"
        email = f"{user_name}@example.com"
        user = User(
            name=user_name,
            fullname=full_name,
            address=[Address(email_address=email)]
        )
        users_to_add.append(user)

    # Adicionando usuários ao banco de dados e fazendo flush para obter os IDs
    # Enviando para o banco de dados (Persistência de dados)
    session.add_all(users_to_add)
    session.flush() # Garante que os usuários tenham IDs antes de associar endereços


    session.commit()

    print("Usuários e endereços adicionados com sucesso!")

    print("\n--- Consultando TODOS os usuários ---")
    for user in session.query(User).all():
        print(user)

    print('Recuperando usuários a partir de condição de filtragem')
    stmt = select(User).where(User.name.in_(["juliana", "sandy"]))
    for user in session.scalars(stmt):
        print(user)

    stmt_address = select(Address).where(Address.user_id.in_([2]))
    for address in session.scalars(stmt_address):
        print(address)

    # Consultando dados
    print("\nConsultando usuários:")
    for user in session.query(User).all():
        print(user)

    print("\n--- Consultando usuários com nome que começa com 'b' (filter com like) ---")
    for user in session.query(User).filter(User.name.like('b%')).all():
        print(user)

    print("\n--- Consultando usuários ordenados por nome (order_by) ---")
    for user in session.query(User).order_by(User.name).all():
        print(user)

    print("\n--- Consultando usuários ordenados por nome (order_by DESC) ---")
    for user in session.query(User).order_by(User.name.desc()).all():
        print(user)

    print("\n--- Consultando os 2 primeiros usuários (limit) ---")
    for user in session.query(User).limit(2).all():
        print(user)

    # --- INNER JOIN ---
    # Retorna apenas as linhas onde há correspondência em ambas as tabelas.
    print("\n--- INNER JOIN: Usuários e seus endereços ---")
    for user, address in session.query(User, Address).join(Address).all():
        print(f"User: {user.name}, Address: {address.email_address}")

    # --- LEFT JOIN (ou LEFT OUTER JOIN) ---
    # Retorna todas as linhas da tabela da esquerda e as correspondências da tabela da direita.
    # Se não houver correspondência na direita, os valores serão NULL.
    print("\n--- LEFT JOIN: Usuários e seus endereços (incluindo usuários sem endereço) ---")
    for user, address in session.query(User, Address).outerjoin(Address).all():
        print(f"User: {user.name}, Address: {address.email_address if address else 'N/A'}")

    # --- RIGHT JOIN (simulado com LEFT JOIN invertido) ---
    # Retorna todas as linhas da tabela da direita e as correspondências da tabela da esquerda.
    # Se não houver correspondência na esquerda, os valores serão NULL.
    print("\n--- RIGHT JOIN: Endereços e seus usuários (incluindo endereços sem usuário) ---")
    for address, user in session.query(Address, User).outerjoin(User).all():
        print(f"Address: {address.email_address}, User: {user.name if user else 'N/A'}")

    # --- FULL OUTER JOIN ---
    # Retorna todas as linhas de ambas as tabelas, com NULLs onde não há correspondência.
    print("\n--- FULL OUTER JOIN: Usuários e Endereços (todas as correspondências e não correspondências) ---")
    for user, address in session.query(User, Address).outerjoin(Address, full=True).all():
        print(f"User: {user.name if user else 'N/A'}, Address: {address.email_address if address else 'N/A'}")

    print("\n--- Contando o número total de usuários (func.count) ---")
    total_users = session.query(func.count(User.id)).scalar()
    print(f"Total de usuários: {total_users}")

    print("\n--- Atualizando o nome completo de um usuário ---")
    user_to_update = session.query(User).filter_by(name='alice').first()
    if user_to_update:
        user_to_update.fullname = "Alice Wonderland"
        session.commit()
        print(f"Usuário atualizado: {user_to_update}")

    print("\n--- Excluindo um usuário ---")
    user_to_delete = session.query(User).filter_by(name='patrick').first()
    if user_to_delete:
        session.delete(user_to_delete)
        session.commit()
        print(f"Usuário excluído: {user_to_delete.name}")

    print("\n--- Consultando usuários por nome (filter_by) ---")
    for user in session.query(User).filter_by(name='alice').all():
        print(user)
        for address in user.address:
            print(f"  - {address}")

    print("\nConsultando endereços:")
    for address in session.query(Address).all():
        print(address)

stmt = session.query(User).join(Address).filter(Address.email_address == "patrick@example.com").statement
print("\nConsultando usuários com email patrick@example.com:")
result = session.execute(stmt)
for user in result.scalars():
    print(user)
    for address in user.address:
        print(f"  - {address}")
