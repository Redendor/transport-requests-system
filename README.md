# Transport Requests System — Back-End REST API

API REST corporativa em **Python / Django + Django REST Framework** construída sob princípios de **Clean Architecture e SOLID** para solicitação, cotação, aprovação e rastreabilidade de transportes de cargas (**Fracionado**, **Dedicado**, **Frota Própria**) e operações de **Munck / Guindaste**, substituindo fluxos manuais por e-mail e planilhas por um back-end centralizado e auditável.

## Arquitetura (Clean Architecture)

```text
backend/
├── core/                            # Configurações Django, WSGI/ASGI, health check e roteamento raiz
├── manage.py                        # CLI administrativa do Django
├── setup_users.py                   # Seed de usuários de demonstração por perfil
└── transport/
    ├── domain/                      # Entidades puras, contratos de repositório e interfaces de serviço
    ├── application/                 # Casos de uso (use_cases), DTOs e cleaners SOLID
    ├── infrastructure/              # Mappers e repositórios concretos (Django ORM) + SMTP
    ├── presentation/                # ViewSets / Controllers REST (DRF)
    ├── migrations/                  # Histórico versionado de migrações de banco
    ├── assets/                      # Logo inline anexado via MIME nos e-mails HTML
    ├── email_service.py             # Serviço de disparo HTML (multipart/related) para transportadoras
    └── tests.py                     # Suíte de testes automatizados (domínio, use cases e API)
deploy/                              # Templates systemd (Gunicorn), script de setup e .env de produção
```

## Principais Recursos da API

- **Autenticação por Token & Perfis (RBAC):** `SOLICITANTE`, `CONTROLADOR` e `ADMINISTRADOR` via `rest_framework.authtoken`.
- **Domínios Segregados (SOLID):**
  - `TransportRequest` (`/api/transport/requests/`) para cargas Fracionadas, Dedicadas e Frota Própria, com `CargoItem` e anexos múltiplos (`TransportAttachment`).
  - `CraneRequest` (`/api/transport/crane-requests/`) dedicado a operações de Munck/Guindaste com gestão de orçamentos (`CraneAttachment`), mantendo retrocompatibilidade em endpoints legados.
  - `JointRequest` (`/api/transport/joint_requests/`) para consolidação de solicitações conjuntas.
- **Regras de Negócio & Validação de Cotação (LIS):** verificação de unicidade de código LIS (`VerifyLisUseCase`), validação de transições de status, registro de cotação inicial/obtida e justificativa de rejeição.
- **Disparo Automático para Transportadoras:** envio de e-mail transacional HTML + texto puro (`multipart/related`) com logo inline (`MIMEImage`), dimensões da carga, endereços completos e centro de custo.
- **Banco de Dados Flexível:** SQLite em desenvolvimento local e MariaDB/MySQL em produção via variáveis de ambiente (`DB_ENGINE=mariadb` + `PyMySQL`).

## Principais Endpoints

| Método | Rota | Descrição |
| :---: | :--- | :--- |
| `GET` | `/` | Metadados e índice de rotas da API |
| `GET` | `/health/` | Probe de disponibilidade (`{"status": "ok"}`) |
| `POST` | `/api/transport/auth/login/` | Autenticação e emissão de Token DRF |
| `GET` / `POST` | `/api/transport/requests/` | Listagem e criação de solicitações de transporte |
| `PATCH` | `/api/transport/requests/{id}/` | Atualização de status, cotação, LIS e reabertura |
| `GET` / `POST` | `/api/transport/crane-requests/` | Gestão dedicada de solicitações de Munck/Guindaste |
| `GET` / `POST` | `/api/transport/joint_requests/` | Consolidação de solicitações conjuntas |
| `GET` / `POST` | `/api/transport/users/` | Gestão de usuários e perfis (RBAC) |

## Stack Tecnológica

- **Linguagem & Framework:** Python 3.12+, Django 6, Django REST Framework, `django-cors-headers`
- **Banco de Dados:** SQLite (dev) / MariaDB (prod via `PyMySQL`)
- **Servidor de Produção:** Gunicorn + `systemd` (`deploy/`)

## Como Executar Localmente

1. **Clone e acesse o repositório:**
   ```bash
   git clone https://github.com/Redendor/transport-requests-system.git
   cd transport-requests-system
   ```

2. **Crie o ambiente virtual e instale as dependências:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate

   pip install -r requirements.txt
   ```

3. **Configure as variáveis de ambiente:**
   ```bash
   cp .env.example .env
   ```

4. **Aplique as migrações, popule usuários demo e inicie a API:**
   ```bash
   cd backend
   python manage.py migrate
   python setup_users.py
   python manage.py runserver
   ```

5. **Execute a suíte de testes automatizados:**
   ```bash
   python manage.py test transport -v 2
   ```

### Credenciais de Demonstração (`setup_users.py`)

| Perfil | Usuário | Senha |
| :--- | :--- | :--- |
| Administrador | `admin` | `admin123` |
| Solicitante | `9999` | `123456` |
| Controlador | `8888` | `123456` |

> **Nota de Segurança:** Em produção, utilize `DJANGO_DEBUG=False`, uma `DJANGO_SECRET_KEY` forte e credenciais de banco/SMTP exclusivamente via `.env`.
