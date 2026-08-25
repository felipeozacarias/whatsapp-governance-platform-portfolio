## Objetivo

Descreva o problema e o resultado esperado.

## Alterações

- [ ] Código
- [ ] Testes
- [ ] Documentação
- [ ] ADR, quando aplicável

## Evidências

Informe comandos executados, resultados e capturas sanitizadas quando úteis.

## Riscos e segurança

- [ ] Não inclui dados reais, credenciais ou sessões
- [ ] Não permite envio sem aprovação
- [ ] Não introduz conflito ou duplicidade silenciosa
- [ ] Possui rollback ou reversão clara

## Checklist de qualidade

- [ ] `ruff check .`
- [ ] `mypy apps connectors`
- [ ] `bandit -q -r apps connectors`
- [ ] `pytest --cov-fail-under=70`
