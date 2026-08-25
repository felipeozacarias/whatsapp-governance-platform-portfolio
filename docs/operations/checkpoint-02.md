# Checkpoint 02 — Ingestão segura e conector Playwright somente leitura

## Concluído

- branch dedicada `agent/playwright-readonly-connector`;
- contrato de conector explicitamente somente leitura;
- Playwright com perfil local fora do Git;
- extrator isolado e testado com fixture determinística;
- descoberta de metadados de conversas;
- política de lista de permissão, bloqueio e modo somente metadados;
- importação idempotente;
- preservação de versões editadas e estado apagado;
- trilha de execução da ingestão;
- endpoint de autorização;
- primeiro baseline Alembic;
- scripts Windows para autenticação e descoberta;
- testes de contrato, API e integração.

## Não executado

- login real em uma conta do WhatsApp;
- importação de dados pessoais;
- abertura automática de conversas;
- envio, resposta ou reação;
- push para o GitHub, bloqueado neste ambiente pela ausência do GitHub CLI e de
  um repositório remoto previamente criado.

## Evidências

- 14 testes aprovados;
- cobertura total do backend: 97%;
- fixture Playwright executada com Chromium do sistema;
- idempotência validada;
- três revisões preservadas no cenário de edição e exclusão;
- conteúdo bloqueado não foi importado.

## Próximo checkpoint

Validar a descoberta no Windows com sessão local, registrar evidências de
seletores e criar o PR da Fase 2 antes de avançar para follow-ups e prioridades.
