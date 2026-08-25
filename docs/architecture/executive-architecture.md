# Arquitetura executiva — POC 0.1.0

## Decisão recomendada

Adotar uma arquitetura híbrida evolutiva:

1. **POC local:** FastAPI, SQLite, painel web e conector simulado;
2. **MVP controlado:** Playwright em Windows para captura autorizada, backend desacoplado e aprovação humana;
3. **Evolução profissional:** PostgreSQL, armazenamento protegido, observabilidade e backend em nuvem;
4. **Destino empresarial:** avaliar WhatsApp Cloud API quando houver número e contexto Business adequados.

## Diagrama textual

```text
[WhatsApp Web / Importação / E-mail]
               |
        [Conectores isolados]
               |
      [Normalização + Idempotência]
               |
       [API FastAPI / Regras]
         |        |        |
   [SQLite]   [Auditoria] [Alertas]
         |
   [Painel web principal]
         |
[Excel/Sheets leitura — fases futuras]
```

## Princípios

- Banco como fonte oficial;
- Conectores substituíveis;
- Autorização antes do processamento completo;
- Nenhum envio sem aprovação individual;
- Conteúdo externo tratado como dado não confiável;
- Dados reais somente em produção;
- Portfólio somente com dados fictícios ou anonimizados;
- Testes e documentação junto com cada incremento.

## Matriz tecnológica resumida

| Alternativa | Papel recomendado | Pontos fortes | Riscos principais |
|---|---|---|---|
| WhatsApp Cloud API | Destino empresarial | Oficial, webhooks, integrações estáveis | Requer ativos Business, regras e custos por uso |
| Playwright | Principal POC WhatsApp Web | Auto-wait, async, tracing e boa testabilidade | Interface não oficial e mutável; risco operacional |
| Selenium | Comparação/fallback | Ecossistema maduro e padrão WebDriver | Maior gestão explícita de esperas e drivers |
| AllWhatsPy | Referência técnica | Abstrações prontas em português | Projeto externo e acoplado à interface do WhatsApp Web |

## Escopo efetivamente executado

- Estrutura do monorepositório;
- API e banco;
- Modelo mínimo;
- Dados fictícios;
- Painel básico;
- Testes e CI;
- Documentação e ADRs;
- Interface abstrata de conector.

## Fora do escopo desta fase

- Login e MFA;
- WhatsApp real;
- IA;
- Anexos;
- Follow-ups automáticos;
- Alertas externos;
- Excel e Google Sheets;
- Nuvem;
- Envio de mensagens.
