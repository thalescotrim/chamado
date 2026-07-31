# Chamado TI

Sistema web responsivo para abertura, acompanhamento e gestão de chamados internos de tecnologia.

## Recursos

- autenticação de usuários e administradores;
- abertura e acompanhamento de chamados;
- gestão de prioridade e status;
- painel administrativo de usuários;
- solicitações de redefinição de senha;
- relatórios com filtros e exportação para Excel;
- API protegida por token;
- interface responsiva para celular, tablet e computador.

## Tecnologias

Python, Flask, SQLAlchemy, Flask-Login, HTML, CSS, JavaScript e SQLite/MySQL.

## Instalação

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python start.py
```

Linux/macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python start.py
```

Acesse `http://127.0.0.1:5000`.

## Primeiro acesso

Por padrão, quando nenhum administrador existe:

- usuário: `admin`
- senha: `admin123`

O sistema exige a troca da senha no primeiro acesso. Altere `ADMIN_USERNAME` e `ADMIN_PASSWORD` no `.env` antes de publicar.

## Acesso pelo celular na mesma rede

Execute o projeto no computador e descubra o IP local com `ipconfig` no Windows. No celular, conectado ao mesmo Wi‑Fi, abra:

```text
http://IP-DO-COMPUTADOR:5000
```

Exemplo: `http://192.168.0.15:5000`.

## Banco de dados

A configuração padrão usa SQLite. Para MySQL, defina no `.env`:

```env
DATABASE_URL=mysql+mysqlconnector://usuario:senha@localhost/chamado_db
```

## Segurança

Nunca envie o arquivo `.env` ao GitHub. As credenciais ficam apenas nas variáveis de ambiente. Troque as senhas e tokens que existiam em versões antigas do projeto.

## Produção

Para uma execução local mais estável no Windows:

```bash
waitress-serve --host=0.0.0.0 --port=5000 start:app
```

Para publicação externa, use um provedor compatível com Python e configure as variáveis do `.env` no painel do serviço.

## Recursos da versão 2.1

- Dashboard com métricas globais e filtros por status.
- Página individual para cada chamado.
- Conversa registrada entre solicitante e equipe de TI.
- Histórico de criação, comentários e mudanças de status.
- Migração automática para bancos SQLite antigos, sem exclusão dos dados.
- Exportação de relatórios em Excel.
- Interface responsiva para desktop e celular.

### Atualização usando um banco antigo

Copie o arquivo `instance/banco.sqlite` antigo para esta versão e execute `python start.py`.
As colunas e tabelas novas são criadas automaticamente.
