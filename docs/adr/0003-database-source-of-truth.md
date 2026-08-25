# ADR 0003 — Banco como fonte oficial

- Status: Aceito
- Data: 2026-08-06

## Contexto

Excel, Google Sheets e painel não podem ser fontes concorrentes sem gerar conflitos.

## Decisão

SQLite será a fonte oficial da POC e PostgreSQL será a evolução. Planilhas começam somente leitura.

## Consequências

- Rastreabilidade e consistência;
- Sincronização futura controlada;
- Migrações obrigatórias;
- Exportações não alteram o dado oficial na primeira fase.
