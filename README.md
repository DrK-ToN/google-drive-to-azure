# P2- CNII — Google Drive → Azure Blob Storage

Aplicação para copiar arquivos de uma pasta do Google Drive para um container no Azure Blob Storage.

## Deploy no Vercel

### 1. Push para o GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/SEU_USUARIO/SEU_REPO.git
git branch -M main
git push -u origin main
```

### 2. Conectar no Vercel

1. Acesse [vercel.com](https://vercel.com) e faça login com seu GitHub
2. Clique em **Add New → Project**
3. Importe o repositório recém-criado
4. Em **Environment Variables**, adicione:

| Variable | Value |
|---|---|
| `AZURE_CONNECTION_STRING` | (já está no código, opcional) |
| `AZURE_CONTAINER_NAME` | `aluno-everton` |
| `GOOGLE_DRIVE_FOLDER_ID` | `1GXJeu0y6Z7M1PVdZlk_zEvchjcjQT-8d` |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | Conteúdo completo do `service-account.json` (como string JSON) |

5. Clique em **Deploy**

O Vercel detectará automaticamente o `vercel.json` e fará o build.

### 3. Variáveis de ambiente no Vercel

A `GOOGLE_SERVICE_ACCOUNT_JSON` deve conter **todo o conteúdo** do arquivo `service-account.json` em uma única linha (sem quebras). Exemplo:

```
{"type":"service_account","project_id":"...","private_key":"-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n","client_email":"...",...}
```

## Execução local

```bash
pip install -r requirements.txt
# Coloque o service-account.json na raiz
# Edite o .env com o GOOGLE_DRIVE_FOLDER_ID
python webapp.py
# Acesse http://localhost:5000
```

## Endpoints da API

| Rota | Descrição |
|---|---|
| `GET /` | Interface web |
| `GET /api/origem` | Lista arquivos do Google Drive |
| `GET /api/destino` | Lista blobs do Azure |
| `POST /api/transferir` | Inicia transferência |
| `GET /api/stream` | SSE com log em tempo real |
