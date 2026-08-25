# ADR 0005 — Playwright somente leitura antes de qualquer automação de envio

## Status

Aceita na Fase 2.

## Contexto

A plataforma precisa avaliar o WhatsApp Web sem acoplar o domínio à interface e
sem criar risco de envio acidental. Seletores de aplicações de terceiros podem
mudar sem aviso.

## Decisão

- Playwright é o candidato principal da prova técnica;
- o conector implementa somente o contrato de leitura;
- não existe método de envio na interface base;
- autenticação fica em perfil local ignorado pelo Git;
- seletores ficam em um módulo isolado;
- a validação automatizada usa fixture determinística;
- a validação real em Windows será manual, controlada e sem abrir chats
  automaticamente nesta fase.

## Consequências

### Positivas

- reduz risco de envio acidental;
- permite substituir Playwright por API oficial;
- torna falhas de seletor observáveis;
- facilita testes de contrato.

### Negativas

- descoberta real depende da interface atual;
- o histórico integral não é garantido;
- a prova precisa ser repetida após mudanças relevantes do WhatsApp Web.
