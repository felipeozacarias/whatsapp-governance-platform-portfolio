# ADR 0001 — Monorepositório

- Status: Aceito
- Data: 2026-08-06

## Contexto

O projeto começa com um desenvolvedor e componentes fortemente relacionados.

## Decisão

Manter API, painel, conectores, infraestrutura, testes e documentação no mesmo repositório.

## Consequências

- Mudanças completas em um único pull request;
- CI e versionamento coordenados;
- Menor custo de governança;
- Necessidade de organização clara por diretórios.
