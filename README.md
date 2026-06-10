# Projeto ONG

Aplicação simples para gerenciar projetos de uma ONG com cadastro, listagem, edição e exclusão.

## Estrutura

- `backend/` - API Flask para CRUD de projetos e integração com MongoDB
- `frontend/` - SPA estática em `index.html`
- `docker-compose.yml` - define os serviços `api` e `mongo`

## Recursos

- Listar projetos
- Filtros dinâmicos por status e tema
- Ordenação por nome, status e número de beneficiários
- Cadastrar e editar projetos com campos temáticos para comunidades carentes
- Deletar projetos
- Suporte a status `Agendado` com data, horário de início e término
- Métricas dinâmicas por status e tema

## Requisitos

- Docker e Docker Compose

## Execução

1. A partir da raiz do projeto:

```bash
docker-compose up --build
```

2. A API ficará disponível em `http://localhost:5000`
3. Abra `frontend/index.html` no navegador para usar a interface

## API

- `GET /projetos` - lista todos os projetos
- `POST /projetos` - cria um projeto
- `GET /projetos/<id>` - obtém projeto por id
- `PUT /projetos/<id>` - atualiza projeto por id
- `DELETE /projetos/<id>` - remove projeto por id

### Campos do projeto

- `tema` (string)
- `nome` (string)
- `descricao` (string)
- `status` (string)
- `local` (string)
- `parceiros` (string)
- `beneficiarios` (inteiro)
- `data_inicio` (string, opcional para `Agendado`)
- `data_fim` (string, opcional para `Agendado`)
- `horario_inicio` (string, opcional para `Agendado`)
- `horario_fim` (string, opcional para `Agendado`)

## Desenvolvimento

Se quiser rodar a API localmente sem Docker:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Observações

- O frontend atual é um arquivo estático `frontend/index.html` e faz chamadas diretas para `http://localhost:5000`.
- O MongoDB é persistido no volume Docker `mongo_data`.
