# Guia Windows — GitHub e Fase 2

## 1. Abrir o PowerShell

No Windows 10, abra o menu Iniciar, pesquise por `PowerShell` e execute o
**Windows PowerShell** como usuário normal. Administração só é necessária para
instalações que o Windows solicitar.

## 2. Escolher uma pasta de trabalho

```powershell
Set-Location $HOME\Documents
New-Item -ItemType Directory -Force -Path .\Projetos | Out-Null
Set-Location .\Projetos
```

## 3. Restaurar o bundle recebido

Copie `WhatsApp_Governance_Platform_v0.2.0.bundle` para a pasta `Projetos` e rode:

```powershell
git clone .\WhatsApp_Governance_Platform_v0.2.0.bundle whatsapp-governance-platform
Set-Location .\whatsapp-governance-platform
git status
git log --oneline --decorate -5
```

## 4. Instalar e autenticar o GitHub CLI

```powershell
winget install --id GitHub.cli
```

Feche e reabra o PowerShell, depois confirme:

```powershell
gh --version
gh auth login
```

Escolha:

1. `GitHub.com`;
2. `HTTPS`;
3. autenticação pelo navegador;
4. autorize a conta `felipeozacarias`.

Valide:

```powershell
gh auth status
```

## 5. Criar o repositório privado e enviar o baseline

Na raiz do projeto:

```powershell
gh repo create felipeozacarias/whatsapp-governance-platform `
  --private `
  --source=. `
  --remote=origin `
  --push `
  --description "Governed WhatsApp conversation, follow-up and QA automation platform"
```

Confirme:

```powershell
git remote -v
git branch -vv
gh repo view --web
```

## 6. Preparar o ambiente Python

```powershell
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
python -m playwright install chromium
Copy-Item .env.example .env
```

A alteração de política vale apenas para a janela atual do PowerShell.

## 7. Recriar o banco fictício da POC

A Fase 2 introduziu o primeiro baseline Alembic. Como o banco anterior contém
somente dados fictícios, remova-o antes da migração:

```powershell
New-Item -ItemType Directory -Force -Path .\data | Out-Null
Remove-Item .\data\whatsapp_governance.db -ErrorAction SilentlyContinue
alembic upgrade head
```

## 8. Executar qualidade e aplicação

```powershell
ruff check .
mypy apps connectors
bandit -q -r apps connectors
pytest --cov-fail-under=70
uvicorn apps.api.app.main:app --reload
```

## 9. Autenticar o WhatsApp Web localmente

Somente depois de revisar a lista de bloqueio e o `.gitignore`:

```powershell
python .\scripts\whatsapp_auth.py
```

O QR Code deve ser escaneado pelo próprio usuário. Não compartilhe a pasta
`playwright\.auth`.

## 10. Executar descoberta somente leitura

```powershell
python .\scripts\whatsapp_discover.py
```

A Fase 2 apenas lista metadados. Ela não envia mensagens.
