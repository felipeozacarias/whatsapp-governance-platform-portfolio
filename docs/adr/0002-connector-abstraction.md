# ADR 0002 — Conectores substituíveis

- Status: Aceito
- Data: 2026-08-06

## Contexto

Automação do WhatsApp Web é frágil e a API oficial pode se tornar a opção preferencial.

## Decisão

O núcleo depende de uma interface `ConversationConnector`, não de Playwright, Selenium ou API específica.

## Consequências

- Menor acoplamento;
- Provas comparativas isoladas;
- Migração futura sem reconstruir regras, banco e painel;
- Necessidade de normalização comum.
