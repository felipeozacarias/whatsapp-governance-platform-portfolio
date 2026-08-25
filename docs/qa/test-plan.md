# Plano de testes — Fase 1

## Objetivo

Validar que a fundação da plataforma funciona com dados fictícios, sem acesso a serviços externos.

## Escopo

- Inicialização da API;
- Health check e banco;
- Seed idempotente;
- Listagem e criação de contatos;
- Listagem e criação de conversas;
- Listagem e criação de assuntos;
- Indicadores do dashboard;
- Auditoria das criações.

## Estratégia

- Unitários para enums e contratos;
- Integração HTTP com FastAPI TestClient;
- Banco SQLite temporário por teste;
- Cobertura mínima de 70%;
- CI em pull requests.

## Riscos

- Diferenças SQLite/PostgreSQL;
- Falhas de caminho no Windows;
- Acoplamento indevido ao frontend;
- Dados demo não idempotentes.

## Critérios de saída

- Testes aprovados;
- Cobertura acima da meta;
- API e painel iniciam sem credenciais;
- Nenhum tráfego para WhatsApp ou IA;
- Documentação de execução disponível.
