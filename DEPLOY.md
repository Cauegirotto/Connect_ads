# Colocar o ConnectAds no ar (Render, grátis)

> **Modo rápido (demonstração):** só o Render. O banco SQLite é criado no build com os
> dados do seed e volta ao estado inicial quando o servidor reinicia. Pule a etapa 2 (Supabase).
> **Modo com dados permanentes:** siga a etapa 2 e adicione `DATABASE_URL` no Render.

Tempo estimado: 20–30 minutos. Você vai precisar de 3 contas gratuitas: **GitHub**, **Supabase** e **Render**.

> O projeto já está pronto para produção: `requirements.txt`, `build.sh`, `render.yaml`
> e o `settings.py` já leem as variáveis abaixo. Você só precisa seguir os passos.

---

## 1. Subir o código para o GitHub

1. Crie um repositório **vazio** em https://github.com/new (nome: `connectads`, pode ser **Private**). Não marque README nem .gitignore.
2. No PowerShell, dentro da pasta do projeto (onde está o `manage.py`):

```powershell
git init
```

```powershell
git add .
```

```powershell
git commit -m "ConnectAds v8 pronto para deploy"
```

```powershell
git branch -M main
```

Troque `SEU-USUARIO` pelo seu usuário do GitHub:

```powershell
git remote add origin https://github.com/SEU-USUARIO/connectads.git
```

```powershell
git push -u origin main
```

> O `.gitignore` já impede que `.env`, `db.sqlite3`, `venv/` e `media/` subam.
> As **migrations agora vão para o Git** (o banco do Supabase precisa delas).

---

## 2. Criar o banco no Supabase

1. Entre em https://supabase.com → **New project**.
2. Nome: `connectads` · Região: **South America (São Paulo)** · crie uma **senha do banco** e guarde.
3. Quando o projeto terminar de criar, clique em **Connect** (topo da página).
4. Em **Connection string → URI**, escolha **Session pooler** (porta 5432).
   *Importante:* use o **pooler**, não a "Direct connection" — o Render não conecta na direta.
5. Copie a URL. Ela parece com:
   ```
   postgresql://postgres.abcdefgh:[YOUR-PASSWORD]@aws-0-sa-east-1.pooler.supabase.com:5432/postgres
   ```
6. Troque `[YOUR-PASSWORD]` pela senha do passo 2 (sem os colchetes).
   Se a senha tiver `@`, `#`, `/` ou `:`, é mais fácil criar outra só com letras e números.

---

## 3. Criar o site no Render

1. Entre em https://render.com com sua conta do GitHub.
2. **New → Blueprint** → escolha o repositório `connectads`.
3. O Render lê o `render.yaml` e pede:
   - **SEED_PASSWORD** → a senha que os logins de demonstração vão usar no site
     (ex.: algo só seu; **não use `teste12345`** em site público).
   - *(Opcional, modo permanente)* depois de criado, em **Environment**, adicione **DATABASE_URL** com a URL do Supabase.
4. Clique em **Apply**. O primeiro build leva uns 3–5 minutos
   (instala, aplica as migrations no Supabase e cria os dados de demonstração).
5. Quando aparecer **Live**, abra o endereço `https://connectads-xxxx.onrender.com`.

Logins (todos com a senha que você pôs em `SEED_PASSWORD`):

| Papel | E-mail |
|---|---|
| Admin | admin@connectads.com |
| Mabeco (empresa) | mabeco@conectads.com |
| Estetic Face (empresa) | esteticface@conectads.com |
| TechStore (empresa) | empresa1@conectads.com |
| Micro influenciador | micro@conectads.com |
| Gestor de tráfego | gestor@conectads.com |
| Macro influenciador | macro@conectads.com |

---

## 4. No dia da apresentação

- **Abra o site uns 5 minutos antes.** No plano grátis ele "dorme" após 15 min sem acesso
  e a primeira visita demora até ~1 minuto para acordar. Depois disso fica rápido.
- Deixe uma aba aberta durante a apresentação.
- Prints/imagens enviados no site podem sumir quando o servidor reinicia (limitação do plano grátis).
  Os **dados** (campanhas, propostas, carteira) ficam salvos no Supabase.
- Pagamento e saque são **telas de demonstração**: o botão final mostra um aviso e nada é cobrado.

Roteiro sugerido (5 min):
1. Home → explica a proposta.
2. Login **Mabeco** → painel → *Adicionar crédito* (Pix / cartão 12x) → *Nova campanha*.
3. Login **micro** → *Campanhas* → abre a da Mabeco → mostra o **valor líquido** → envia proposta.
4. Login **Mabeco** → *Propostas recebidas* → aprova (valor fica retido).
5. Login **micro** → envia entrega → login **Mabeco** → aprova → login **micro** → *Saque*.

---

## 5. Atualizar o site depois

Qualquer mudança no código:

```powershell
git add .
```

```powershell
git commit -m "descreva a mudança"
```

```powershell
git push
```

O Render faz o deploy sozinho a cada `push`.

---

## Problemas comuns

| Sintoma | Causa / solução |
|---|---|
| Build falha em `migrate` com erro de conexão | `DATABASE_URL` errada: confira se é a do **Session pooler** e se trocou `[YOUR-PASSWORD]`. |
| `Bad Request (400)` | Domínio novo não liberado: adicione-o em `ALLOWED_HOSTS` no Render (Environment). O domínio `.onrender.com` já é liberado sozinho. |
| `CSRF verification failed` ao logar | Use sempre o endereço `https://`. Domínio próprio: adicione em `CSRF_TRUSTED_ORIGINS`. |
| Site sem estilo | Veja no log do build se o `collectstatic` rodou. |
| Banco do Supabase "pausado" | Projetos grátis pausam após ~1 semana sem uso: entre no painel do Supabase e clique em **Restore**. |
