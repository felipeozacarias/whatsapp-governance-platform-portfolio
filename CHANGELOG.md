# Changelog

Todas as mudanças relevantes deste projeto serão documentadas neste arquivo.

## [Unreleased]

### Planned

- evolução da governança e priorização;
- observabilidade adicional;
- expansão de testes de contrato e integração;
- suporte futuro a novos conectores somente leitura.

## [0.3.0] - 2026-08-24

### Added

- classificação explícita `GROUP`, `INDIVIDUAL` e `UNKNOWN`;
- `classification_source`;
- `classification_confidence`;
- classificação em camadas com comportamento fail-closed;
- reconciliação por identidade e filtro nativo de grupos;
- persistência explícita da classificação;
- compatibilidade controlada com `is_group`;
- migração Alembic `21ba53906e8b`;
- backfill de registros legados;
- índices para os novos campos de classificação;
- testes adicionais de classificação, persistência e API.

### Validated

- execução real controlada do WhatsApp Web;
- 533 conversas avaliadas;
- 166 grupos;
- 362 conversas individuais;
- 5 conversas mantidas como `UNKNOWN`;
- 528 conversas classificadas explicitamente;
- nenhuma conversa aberta durante a descoberta;
- nenhuma mensagem enviada ou alterada;
- nenhum título, número ou conteúdo de mensagem exibido;
- Alembic upgrade validado;
- Alembic downgrade validado;
- segundo upgrade validado;
- inconsistências após migração: zero;
- Painel HTTP 200;
- Swagger HTTP 200;
- Health HTTP 200;
- endpoint de conversas HTTP 200;
- `API_STRUCTURE_GATE: PASS`;
- `OPENAPI_STRUCTURE_GATE: PASS`;
- 23 testes aprovados;
- cobertura local de 97.02%;
- Ruff, MyPy e Bandit aprovados.

### Security

- sessão Playwright mantida fora do Git;
- bancos locais mantidos fora do Git;
- nenhum dado pessoal identificado no conteúdo versionado;
- nenhum arquivo sensível rastreado;
- identidade utilizada nos novos commits configurada de forma neutra;
- nenhuma operação de envio pelo conector.

## [0.2.0] - 2026-08-06

### Added

- conector Playwright explicitamente somente leitura;
- perfil local de autenticação ignorado pelo Git;
- extrator de conversas e mensagens visíveis;
- política de autorização, allowlist e blocklist;
- importação idempotente;
- versões de mensagens editadas e apagadas;
- registro de execuções de ingestão;
- endpoint de autorização;
- baseline Alembic;
- scripts de autenticação e descoberta;
- testes de navegador, integração e API;
- documentação operacional.

### Security

- nenhuma operação de envio foi criada;
- conteúdo bloqueado não é persistido;
- sessão do WhatsApp permanece fora do repositório.

## [0.1.0] - 2026-08-06

### Added

- fundação FastAPI e SQLite;
- painel web básico;
- modelo inicial e dados fictícios;
- testes;
- CI;
- Docker;
- documentação arquitetural.
