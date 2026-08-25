# ADR 0004 — Painel web sem build na POC

- Status: Aceito temporariamente
- Data: 2026-08-06

## Contexto

A primeira fase precisa entregar uma interface executável sem adicionar complexidade de build e dependências Node antes da validação do domínio.

## Decisão

Usar HTML, CSS e JavaScript nativos servidos pela API. Avaliar migração para React e TypeScript após estabilizar contratos e fluxos críticos.

## Consequências

- POC executável imediatamente;
- Menos dependências e menor superfície de falha;
- React continua como stack-alvo, não como requisito bloqueador da fundação;
- Migração exigirá preservar os contratos REST.
