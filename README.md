# Projeto SQLAlchemy Core com Docker e PostgreSQL

Este projeto demonstra o uso do SQLAlchemy Core para interagir com um banco de dados PostgreSQL, tudo orquestrado com Docker Compose. A aplicação Python agora inclui um menu interativo para gerenciar dados.

## Estrutura do Projeto

```
.
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
├── Makefile
└── SqlAlquemyCoreApplication/
    └── SqlAlquemyCoreApplication.py
```

-   **`Dockerfile`**: Define a imagem Docker para a aplicação Python. Ele instala as dependências listadas em `requirements.txt` e copia o código da aplicação.
-   **`docker-compose.yml`**: Orquestra dois serviços:
    -   `db`: Um contêiner PostgreSQL para o banco de dados.
    -   `app`: O contêiner da aplicação Python, que se conecta ao serviço `db`.
-   **`requirements.txt`**: Lista as dependências Python necessárias, incluindo `SQLAlchemy` e `psycopg2-binary` (o driver para PostgreSQL).
-   **`.dockerignore`**: Exclui arquivos e diretórios desnecessários (como `.venv`) do contexto de build do Docker, otimizando o processo e evitando erros.
-   **`Makefile`**: Contém atalhos para comandos Docker Compose comuns, facilitando a gestão do ambiente.
-   **`SqlAlquemyCoreApplication/SqlAlquemyCoreApplication.py`**: O script Python principal que contém os exemplos de uso do SQLAlchemy Core, configurado para se conectar ao PostgreSQL e com um menu interativo.

## Como Funciona o Docker Compose

O `docker-compose.yml` é o coração da orquestração. Ele define como os diferentes serviços (contêineres) do seu aplicativo se relacionam e como devem ser configurados.

### Seção `services`

Define os contêineres que compõem sua aplicação.

#### Serviço `db` (PostgreSQL)

```yaml
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: mydatabase
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user -d mydatabase"]
      interval: 5s
      timeout: 5s
      retries: 5
```

-   `image: postgres:13`: Usa a imagem oficial do PostgreSQL versão 13.
-   `environment`: Define variáveis de ambiente que o contêiner PostgreSQL usará para configurar o banco de dados (nome do banco, usuário, senha).
-   `ports: - "5432:5432"`: Mapeia a porta 5432 do contêiner para a porta 5432 da sua máquina local. Isso permite que você acesse o banco de dados diretamente da sua máquina, se necessário.
-   `volumes: - db_data:/var/lib/postgresql/data`: Persiste os dados do banco de dados. `db_data` é um volume nomeado (definido na seção `volumes` abaixo) que garante que seus dados não sejam perdidos quando o contêiner `db` for reiniciado ou removido.
-   `healthcheck`: Define um comando para verificar a saúde do serviço. A aplicação `app` só será iniciada quando o banco de dados estiver pronto para aceitar conexões.

#### Serviço `app` (Aplicação Python)

```yaml
  app:
    build: .
    command: python SqlAlquemyCoreApplication/SqlAlquemyCoreApplication.py
    volumes:
      - .:/app
    depends_on:
      db:
        condition: service_healthy
    environment:
      DATABASE_URL: postgresql://user:password@db:5432/mydatabase
    stdin_open: true # Permite entrada interativa
    tty: true        # Aloca um pseudo-TTY para interação
```

-   `build: .`: Diz ao Docker Compose para construir a imagem deste serviço usando o `Dockerfile` encontrado no diretório atual (`.`).
-   `command: python SqlAlquemyCoreApplication/SqlAlquemyCoreApplication.py`: O comando que será executado quando o contêiner `app` for iniciado. Neste caso, ele executa seu script Python.
-   `volumes: - .:/app`: Mapeia o diretório atual da sua máquina (`.`) para o diretório `/app` dentro do contêiner. Isso é útil para desenvolvimento, pois qualquer alteração no seu código local será refletida instantaneamente no contêiner sem precisar reconstruir a imagem.
-   `depends_on: db: condition: service_healthy`: Garante que o serviço `db` esteja saudável (pronto para conexões) antes que o serviço `app` seja iniciado.
-   `environment: DATABASE_URL: postgresql://user:password@db:5432/mydatabase`: Define uma variável de ambiente `DATABASE_URL` dentro do contêiner `app`. Seu script Python usará essa URL para se conectar ao PostgreSQL. Note que `db` no hostname refere-se ao nome do serviço do banco de dados no `docker-compose.yml`.
-   `stdin_open: true` e `tty: true`: Essas configurações são cruciais para permitir a interação com o menu da aplicação Python no terminal.

### Seção `volumes`

```yaml
volumes:
  db_data:
```

-   `db_data:`: Define um volume nomeado que será usado pelo serviço `db` para persistir os dados do PostgreSQL.

## Como Usar

1.  **Certifique-se de ter o Docker e o Docker Compose instalados.**
2.  **Navegue até o diretório raiz do projeto** no seu terminal (onde estão `Dockerfile`, `docker-compose.yml`, `requirements.txt`, `.dockerignore` e `Makefile`).
3.  **Use os comandos do `Makefile` para gerenciar o ambiente:**

    *   **`make build`**: Constrói as imagens Docker para os serviços definidos no `docker-compose.yml`.
        ```bash
        make build
        ```
    *   **`make up`**: Inicia os contêineres em modo interativo. A aplicação Python será iniciada e você verá o menu no terminal.
        ```bash
        make up
        ```
        Para rodar em segundo plano (detached mode), você pode usar `docker-compose up -d` diretamente.
    *   **`make down`**: Para e remove os contêineres e as redes criadas.
        ```bash
        make down
        ```
    *   **`make logs`**: Exibe os logs de todos os serviços em tempo real.
        ```bash
        make logs
        ```
    *   **`make rebuild`**: Para, reconstrói as imagens e inicia os contêineres novamente. Útil após fazer alterações no `Dockerfile` ou `requirements.txt`.
        ```bash
        make rebuild
        ```
    *   **`make clean-db`**: Para e remove os contêineres, redes e **volumes de dados**, apagando completamente o banco de dados. Use com cautela!
        ```bash
        make clean-db
        ```

## Interagindo com a Aplicação

Após executar `make up`, o menu interativo da aplicação Python será exibido no seu terminal. Siga as instruções na tela para realizar operações como inserir dados, consultar usuários, etc.
