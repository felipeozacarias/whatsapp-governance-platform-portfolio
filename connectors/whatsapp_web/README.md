# Conector WhatsApp Web — somente leitura

Este conector existe para uma prova técnica controlada. Ele não possui método de
envio, resposta, reação ou alteração de conversa.

## Limites da Fase 2

- descobre metadados da lista lateral;
- lê somente mensagens já visíveis na conversa aberta;
- usa perfil persistente local em `playwright/.auth/`;
- não abre conversas automaticamente;
- não envia conteúdo;
- não garante acesso a todo o histórico;
- mantém seletores isolados porque a interface pode mudar.

## Autenticação local no Windows

```powershell
python -m playwright install chromium
python .\scripts\whatsapp_auth.py
```

O diretório de autenticação contém dados sensíveis e está excluído do Git.

## Descoberta

```powershell
python .\scripts\whatsapp_discover.py
```

A descoberta deve ser executada primeiro em um número e ambiente controlados.
Qualquer falha de seletor deve interromper a importação e gerar evidência, nunca
acionar elementos por aproximação.
