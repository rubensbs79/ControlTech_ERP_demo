# ERP Sindicato - Frontend

Frontend do sistema ERP para gestão de sindicato desenvolvido com React e Vite.

## Requisitos

- Node.js 18+
- npm ou yarn

## Instalação

1. Entre na pasta do frontend:
```bash
cd frontend
```

2. Instale as dependências:
```bash
npm install
```

3. Configure o arquivo `.env`:
```bash
cp .env.example .env
```

Edite o arquivo `.env` com a URL da API:
```
VITE_API_URL=http://localhost:8000/api
```

## Executando o servidor de desenvolvimento

```bash
npm run dev
```

O servidor estará disponível em: `http://localhost:5173`

## Build para produção

```bash
npm run build
```

Os arquivos serão gerados na pasta `dist/`.

## Estrutura do Projeto

```
frontend/
├── src/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Header.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   ├── Loading.jsx
│   │   │   └── PrivateRoute.jsx
│   │   ├── usuarios/
│   │   │   └── UsuarioForm.jsx
│   │   └── contribuicoes/
│   │       ├── ContribuicaoForm.jsx
│   │       └── ConciliacaoModal.jsx
│   ├── pages/
│   │   ├── Login.jsx
│   │   ├── Dashboard.jsx
│   │   ├── Usuarios.jsx
│   │   ├── Contribuicoes.jsx
│   │   ├── MinhasContribuicoes.jsx
│   │   ├── Sindicato.jsx
│   │   └── Perfil.jsx
│   ├── services/
│   │   ├── api.js
│   │   ├── authService.js
│   │   ├── usuarioService.js
│   │   ├── contribuicaoService.js
│   │   ├── dashboardService.js
│   │   ├── sindicatoService.js
│   │   └── categoriaService.js
│   ├── context/
│   │   └── AuthContext.jsx
│   ├── utils/
│   │   ├── validators.js
│   │   ├── formatters.js
│   │   └── constants.js
│   ├── App.jsx
│   └── main.jsx
├── package.json
└── README.md
```

## Funcionalidades

- Autenticação com JWT
- Dashboard com gráficos e métricas
- Gerenciamento de usuários (Admin)
- Cadastro e gestão de contribuições
- Upload de comprovantes (PDF/JPG)
- Conciliação de contribuições (Admin)
- Gestão de dados do sindicato (Admin)
- Perfil do usuário

## Tecnologias Utilizadas

- React 18
- Vite
- React Router v6
- Material-UI (MUI)
- Axios
- Recharts (gráficos)
- React Hook Form
- React Toastify

## Notas

- O token JWT é armazenado no localStorage
- As requisições são interceptadas para adicionar o token automaticamente
- Erros 401 redirecionam automaticamente para o login
- O sistema é responsivo e funciona em dispositivos móveis






