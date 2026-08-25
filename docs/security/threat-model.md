# Modelo de ameaças inicial

## Ativos

- Conversas e anexos futuros;
- Banco de dados;
- Sessão do navegador;
- Credenciais de APIs;
- Aprovações e auditoria.

## Ameaças prioritárias

- Exposição de dados reais no Git;
- Sequestro da sessão do WhatsApp;
- Envio sem aprovação;
- Prompt injection em mensagens e documentos;
- Sobrescrita silenciosa em sincronizações;
- Duplicidade de mensagens;
- Acesso externo sem MFA;
- Backup não criptografado.

## Controles da Fase 1

- Dados exclusivamente fictícios;
- `.env`, banco e artefatos privados no `.gitignore`;
- Nenhum conector real;
- Nenhum envio;
- Auditoria de criações;
- Contrato explícito de autorização;
- CI com lint, análise estática, segurança e testes.
