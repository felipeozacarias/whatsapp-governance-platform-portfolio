# WhatsApp Governance Platform — POC 0.3.0

Plataforma de portfólio Tech/QA para ingestão, classificação e governança segura de
conversas, com foco em Quality Engineering, automação, segurança por padrão,
observabilidade e rastreabilidade.

O conector WhatsApp Web utiliza Playwright em modo **somente leitura**. Nenhuma
operação de envio de mensagens é implementada.

> Projeto independente, sem afiliação, endosso ou patrocínio da Meta ou do WhatsApp.

## Objetivo de QA

O projeto demonstra engenharia de qualidade aplicada a uma solução com risco
operacional e dados potencialmente sensíveis:

- arquitetura orientada a riscos e conectores substituíveis;
- classificação explícita e fail-closed de conversas;
- autorização por conversa;
- allowlist e blocklist;
- idempotência e preservação de versões;
- testes unitários, API, integração, contrato e navegador;
- quality gates locais e em CI;
- segurança e privacidade por padrão;
- separação entre sessão, evidências, banco local e código-fonte.

## Capacidades entregues

### Fundação

- FastAPI;
- painel web responsivo;
- SQLite com suporte de evolução para PostgreSQL;
- contatos, conversas, mensagens, assuntos e auditoria;
- dados fictícios para demonstração;
- Docker;
- GitHub Actions;
- ADRs;
- threat model;
- plano de testes.

### Ingestão WhatsApp Web somente leitura

- Playwright com perfil persistente local;
- sessão armazenada em `playwright/.auth/` e excluída do Git;
- autenticação manual por QR Code;
- descoberta de metadados sem envio de mensagens;
- scripts independentes para autenticação e descoberta;
- política de autorização;
- ingestão idempotente;
- histórico de edições e exclusões;
- execução auditável.

### Classificação explícita de conversas

O domínio não depende exclusivamente do campo legado `is_group`.

A classificação utiliza:

```text
ConversationType
├── GROUP
├── INDIVIDUAL
└── UNKNOWN
```

com rastreabilidade adicional por:

```text
classification_source
classification_confidence
```

O comportamento é fail-closed: quando a identidade não pode ser determinada de
forma segura, a conversa permanece `UNKNOWN` em vez de ser convertida
silenciosamente para individual ou grupo.

### Persistência e migração

- `conversation_type`;
- `classification_source`;
- `classification_confidence`;
- compatibilidade temporária com `is_group`;
- migração Alembic com backfill de registros legados;
- upgrade e downgrade validados;
- segundo upgrade validado;
- integridade de classificação após migração validada.

## Validação controlada

Em uma execução local controlada do conector:

```text
Conversas avaliadas: 533
Grupos: 166
Individuais: 362
Unknown: 5
```

528 das 533 conversas foram classificadas explicitamente durante a prova técnica,
com somente 5 permanecendo deliberadamente ambíguas.

A saída operacional não exibiu:

- títulos de conversas;
- números de telefone;
- conteúdo de mensagens;
- URLs de avatar;
- credenciais ou dados de sessão.

Esses números representam apenas evidência agregada da execução controlada e não
fazem parte dos dados de demonstração do repositório.

## Qualidade

Baseline local atual:

```text
Ruff: PASS
MyPy: PASS
Bandit: PASS
Pytest: 23 passed
Coverage: 97.02%
API_STRUCTURE_GATE: PASS
OPENAPI_STRUCTURE_GATE: PASS
```

O endpoint de conversas e o contrato OpenAPI foram validados para:

```text
conversation_type
classification_source
classification_confidence
```

## Arquitetura resumida

```text
WhatsApp Web / fixtures / fontes futuras
                  ↓
       conectores somente leitura
                  ↓
     classificação + autorização
                  ↓
 normalização → idempotência → auditoria
                  ↓
       FastAPI + SQLAlchemy
                  ↓
             Alembic
                  ↓
        SQLite / PostgreSQL
          ↙             ↘
      API/OpenAPI      painel
```

## Requisitos

- Python 3.13+
- Git
- Chromium instalado pelo Playwright
- Git Bash no Windows ou shell compatível
- Docker opcional

## Execução local — Git Bash / Windows

```bash
python -m venv .venv
source .venv/Scripts/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

python -m playwright install chromium

mkdir -p data
python -m alembic upgrade head

python -m uvicorn apps.api.app.main:app \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
```

Acesse:

- Painel: `http://127.0.0.1:8000/`
- Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/api/v1/health`

## Quality gates

```bash
ruff check .
mypy apps connectors
bandit -q -r apps connectors
pytest --cov-fail-under=70
```

O GitHub Actions executa os mesmos gates em pull requests.

## Prova local do WhatsApp Web

A autenticação e a execução real devem ocorrer somente em ambiente local
controlado:

```bash
python scripts/whatsapp_auth.py
python scripts/whatsapp_discover.py
```

O perfil do navegador é sensível e permanece fora do controle de versão.

## Segurança e privacidade

O repositório não deve conter:

- sessões do WhatsApp;
- cookies;
- QR Codes;
- bancos SQLite locais;
- `.env` real;
- números de telefone;
- mensagens reais;
- anexos privados;
- tokens;
- chaves;
- certificados.

Diretórios e padrões sensíveis são excluídos pelo `.gitignore`.

A aplicação não envia mensagens automaticamente e nenhuma funcionalidade de
escrita no WhatsApp faz parte desta POC.

Consulte:

- [SECURITY.md](SECURITY.md)
- [Threat Model](docs/security/threat-model.md)
- [Quality Gates](docs/qa/quality-gates.md)
- [Release Checklist](docs/operations/release-checklist.md)

## Portfólio

Este projeto demonstra competências em:

- Quality Engineering;
- automação de testes;
- Playwright;
- Python;
- FastAPI;
- SQLAlchemy;
- Alembic;
- APIs REST;
- modelagem de domínio;
- testes de integração e contrato;
- CI/CD;
- segurança aplicada a automação;
- engenharia orientada a riscos.

Todos os dados publicamente versionados são fictícios ou agregados.

## Licença

MIT. Consulte [LICENSE](LICENSE).
