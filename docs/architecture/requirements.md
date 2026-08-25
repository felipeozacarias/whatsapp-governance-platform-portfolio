# Requisitos consolidados para a POC

## Funcionais

- RF-001: listar contatos fictícios;
- RF-002: cadastrar contato e auditar a criação;
- RF-003: listar e cadastrar conversas;
- RF-004: listar e cadastrar assuntos por domínio;
- RF-005: apresentar resumo operacional no painel;
- RF-006: preservar estado de autorização da conversa;
- RF-007: permitir evolução por conectores substituíveis.

## Não funcionais

- RNF-001: funcionar localmente no Windows com Python 3.13+;
- RNF-002: utilizar SQLite como fonte oficial da POC;
- RNF-003: possuir health check;
- RNF-004: manter logs estruturados;
- RNF-005: atingir cobertura mínima de 70%;
- RNF-006: não depender de dados reais;
- RNF-007: não armazenar credenciais no código;
- RNF-008: permitir execução por Docker.

## Critérios críticos

- Nenhum envio de mensagem;
- Nenhum acesso a WhatsApp real;
- Banco criado automaticamente;
- Dados fictícios carregados de forma idempotente;
- API e painel disponíveis;
- Testes automatizados aprovados.
