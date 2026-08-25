# Checkpoint 01 — Fundação

## Concluído

- Arquitetura base;
- Repositório profissional;
- API, banco e painel;
- Dados fictícios;
- Modelo mínimo;
- Testes e CI;
- Docker;
- Backlog e documentação.

## Decisões

- Playwright é o principal candidato para a prova WhatsApp Web;
- WhatsApp Cloud API é o destino empresarial a avaliar;
- Nenhuma integração real nesta fase;
- Frontend sem build nesta POC; React permanece no roadmap;
- SQLite é a fonte oficial da POC.

## Pendências

- Executar prova técnica Playwright em Windows;
- Definir seletores e estratégia de sessão;
- Implementar lista de autorização;
- Criar tabelas de versões de mensagens e anexos;
- Introduzir Alembic antes da primeira migração de produção.

## Riscos residuais

- Automação de interface pode deixar de funcionar após mudanças do WhatsApp;
- Histórico integral pode não estar disponível pelo WhatsApp Web;
- Uso com número pessoal exige governança e piloto extremamente controlados.
