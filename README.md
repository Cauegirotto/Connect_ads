# ConnectAds — Marketplace de Divulgação Digital

> Plataforma que conecta **empresas** que querem divulgar produtos/serviços com **divulgadores** (pessoas comuns, gestores de tráfego e influenciadores) interessados em monetizar suas habilidades e audiência.

---

## Objetivo do MVP

Validar o fluxo completo de uma plataforma de marketplace de divulgação digital:

- Empresa cria campanha → divulgador envia proposta → empresa aprova → divulgador entrega → empresa aprova entrega → pagamento liberado → avaliação mútua.

---

## Funcionalidades

- ✅ Cadastro com papel (empresa ou divulgador)
- ✅ Perfis de empresa e divulgador (3 subtipos)
- ✅ Criação e publicação de campanhas
- ✅ Sistema de propostas com UniqueConstraint
- ✅ Sistema de entregas com upload de evidências
- ✅ Pagamento simulado (retenção + liberação)
- ✅ Carteira virtual com histórico de transações
- ✅ Comissão configurável da plataforma
- ✅ Avaliações mútuas com atualização de reputação
- ✅ Notificações internas
- ✅ Mensagens entre empresa e divulgador
- ✅ Dashboard por papel (empresa, divulgador, admin)
- ✅ Django Admin completo
- ✅ Seed de dados para desenvolvimento

---

## Tecnologias

| Tecnologia | Versão |
|---|---|
| Python | 3.12+ |
| Django | 5.0+ |
| Bootstrap | 5.3 (CDN) |
| SQLite | Dev |
| PostgreSQL | Produção (configurado) |

---

## Como instalar

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/connectads.git
cd connectads
```

### 2. Crie e ative o ambiente virtual

```bash
# Linux/macOS
python -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure o ambiente

```bash
cp .env.example .env
# Edite o .env se necessário (o padrão já funciona para desenvolvimento)
```

### 5. Execute as migrações

```bash
python manage.py migrate
```

### 6. Rode o seed de dados

```bash
python manage.py seed
```

### 7. Inicie o servidor

```bash
python manage.py runserver
```

Acesse: **http://127.0.0.1:8000**
Admin: **http://127.0.0.1:8000/admin/**

---

## Usuários de teste

Todos os usuários abaixo são criados pelo comando `seed` com a senha `teste12345`.

| Tipo | E-mail | Senha |
|---|---|---|
| **Admin** | admin@connectads.com | teste12345 |
| **Empresa 1** (TechStore) | empresa1@conectads.com | teste12345 |
| **Empresa 2** (FitLife) | empresa2@conectads.com | teste12345 |
| **Divulgador** (Pessoa Comum) | pessoa@conectads.com | teste12345 |
| **Divulgador** (Gestor Tráfego) | gestor@conectads.com | teste12345 |
| **Divulgador** (Influenciador) | influencer@conectads.com | teste12345 |

---

## Como testar o fluxo completo

### Fluxo da empresa

1. Acesse com `empresa1@conectads.com` / `teste12345`
2. Acesse **Campanhas > Minhas Campanhas**
3. Clique em **Nova campanha** e preencha os dados
4. Publique a campanha (muda de Rascunho para Aberta)
5. Aguarde propostas dos divulgadores
6. Acesse **Propostas > Recebidas** → Aprove uma proposta
7. Acesse **Entregas > Recebidas** → Aprove a entrega
8. O pagamento é liberado automaticamente para o divulgador

### Fluxo do divulgador

1. Acesse com `influencer@conectads.com` / `teste12345`
2. Acesse **Campanhas** e veja as campanhas abertas
3. Clique em uma campanha → **Enviar proposta**
4. Preencha a proposta e envie
5. Aguarde aprovação (notificação interna)
6. Após aprovado: acesse **Propostas > Enviadas** → **Enviar entrega**
7. Após entrega aprovada: veja o saldo em **Carteira**
8. Avalie a empresa em **Propostas > Enviadas**

### Fluxo de avaliação

- Após a entrega ser aprovada, tanto empresa quanto divulgador podem se avaliar
- Acesse a proposta e clique em **Avaliar**
- A média de avaliações é atualizada automaticamente nos perfis

### Como acessar o admin

1. Acesse http://127.0.0.1:8000/admin/
2. Login: `admin@connectads.com` / `teste12345`
3. Principais funcionalidades do admin:
   - **Verificar empresas e divulgadores** (ação em lote)
   - **Destacar campanhas** (is_featured)
   - **Liberar pagamentos retidos** em lote
   - Visualizar todos os dados da plataforma

---

## Como rodar os testes

```bash
# Com pytest
pytest

# Com Django test runner
python manage.py test tests
```

---

## Estrutura de Pastas

```
connectads/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
├── pytest.ini
│
├── connectads/          ← configuração do projeto
│   ├── settings.py      ← settings com python-decouple
│   ├── urls.py          ← roteamento principal
│   ├── wsgi.py
│   └── asgi.py
│
├── core/                ← base (TimeStampedModel, decorators, seed)
│   ├── models.py        ← TimeStampedModel abstrato
│   ├── decorators.py    ← permissões (company_required, promoter_required...)
│   └── management/commands/seed.py
│
├── accounts/            ← User customizado (AUTH_USER_MODEL)
├── companies/           ← CompanyProfile
├── promoters/           ← PromoterProfile (3 subtipos)
├── campaigns/           ← Campaign, CampaignCategory
├── proposals/           ← Proposal + signals
├── deliveries/          ← Delivery + signals
├── payments/            ← Payment, Wallet, Transaction + PaymentService
├── reviews/             ← Review (bidirecional)
├── notifications/       ← Notification
├── messaging/           ← Conversation, Message, Dispute
├── dashboard/           ← Views de dashboard por papel
│
├── templates/
│   ├── base/            ← base.html, navbar.html, footer.html, messages.html
│   ├── core/            ← home.html
│   ├── accounts/        ← register.html, login.html
│   ├── companies/       ← perfil empresa
│   ├── promoters/       ← perfil divulgador
│   ├── campaigns/       ← listagem, detalhe, formulário
│   ├── proposals/       ← enviar, enviadas, recebidas
│   ├── deliveries/      ← enviar, listar, detalhe
│   ├── payments/        ← carteira
│   ├── reviews/         ← formulário de avaliação
│   ├── notifications/   ← lista de notificações
│   ├── messaging/       ← inbox, conversa
│   └── dashboard/       ← dashboards por papel
│
├── static/              ← CSS/JS estáticos
├── media/               ← uploads (avatares, materiais, entregas)
└── tests/               ← testes automatizados
```

---

## Limitações do MVP

- Pagamentos são **simulados** — não há integração com gateway real
- Uploads de mídia são locais (sem CDN ou S3)
- Chat sem websockets — sem atualização em tempo real
- Sem sistema de e-mail transacional configurado
- Sem paginação nas listagens
- Sem rate limiting ou proteção anti-bot

---

## Próximos passos para transformar a ConnectAds em uma startup real

### 💰 Financeiro e pagamentos
- **Integração com Mercado Pago, Stripe ou Pagar.me** — gateway real com split de pagamentos
- **Verificação de identidade (KYC)** — validar CPF/CNPJ antes de sacar
- **Painel financeiro real** — relatórios, notas fiscais, comprovantes

### 🔒 Segurança e compliance
- **Verificação documental** — upload de documentos para verificação do perfil
- **Segurança antifraude** — detecção de entregas falsas e reviews manipulados
- **LGPD** — política de privacidade, consentimento e exclusão de dados
- **Termos de uso** — proteger empresa e divulgadores juridicamente

### 💬 Comunicação e tempo real
- **Chat em tempo real** — Django Channels + WebSockets
- **Push notifications** — Firebase Cloud Messaging
- **E-mail transacional** — SendGrid ou Mailgun (confirmação, recuperação de senha, notificações)

### 🤖 IA e automação
- **IA para sugerir campanhas** — baseada no perfil do divulgador
- **IA para analisar entregas** — detectar baixa qualidade ou conteúdo inadequado
- **Matching automático** — sugerir divulgadores ideais para cada campanha

### 📱 Produto e experiência
- **Aplicativo mobile** — React Native ou Flutter
- **API pública** — Django REST Framework para integrações externas
- **Sistema de ranking** — top divulgadores, campanhas em destaque
- **Planos premium** — destaque de perfil, mais vagas, analytics avançado
- **Assinatura mensal para empresas** — acesso a divulgadores verificados

### 🏗 Infraestrutura
- **PostgreSQL em produção** (configurado, só mudar DATABASE_URL)
- **Deploy** — Railway, Heroku, AWS ECS ou DigitalOcean App Platform
- **CDN + S3** — Cloudflare + Amazon S3 para mídias
- **Cache** — Redis para sessões e caching de queries pesadas
- **Monitoramento** — Sentry para erros, Datadog ou New Relic para performance

### 📊 Analytics e negócio
- **Sistema de disputa** — mediação estruturada com SLA
- **Dashboard de analytics** — ROI das campanhas para empresas
- **Score de qualidade** — algoritmo de reputação mais sofisticado
- **Programa de afiliados** — empresas indicando outras empresas


---

## v6 — Planos, comissão nos dois lados e validação de influenciadores

### Rodar do zero (Windows)
```
setup.bat
python manage.py runserver
```
(ou manualmente: `python manage.py makemigrations` → `migrate` → `seed` → `runserver`)

### Planos para empresas
| Plano | Preço | Campanhas/mês | Destaque | Verificados |
|---|---|---|---|---|
| Free | R$ 0 | 4 | não | não |
| Essential | R$ 69,90 | 12 | sim | sim |
| Deluxe Plus | R$ 149,90 | ilimitado | sim | sim |
Todos veem os insights. A cobrança dos planos é simulada no MVP.

### Comissão progressiva (aplicada a CADA lado)
| Campanhas publicadas no mês | Taxa |
|---|---|
| 1–3 | 10% |
| 4–6 | 8% |
| 7–10 | 6% |
| 11+ | 4% |

Exemplo (R$ 100, taxa 10%): empresa paga R$ 110 · divulgador recebe R$ 90 · plataforma fica com R$ 20.

### Fluxo do dinheiro (simulado, estilo escrow)
1. Proposta aprovada → valor + taxa da empresa ficam **retidos**.
2. Entrega aprovada → divulgador recebe o líquido; plataforma registra as duas taxas.
3. Entrega recusada → estorno integral para a empresa.
O divulgador vê o valor líquido na tela de proposta, antes de enviar.

### Validação de influenciadores (heurística)
O divulgador informa @, seguidores, média de curtidas/views e envia print ou gravação de tela.
O sistema marca como suspeito se: engajamento < 0,5% ou > 20%; taxa declarada diverge da calculada;
seguidores diferem >10% do cadastro; views incompatíveis; ou não há evidência.
**Limitação:** a análise usa números declarados. Detectar seguidores comprados de verdade exige
dados da API da plataforma ou revisão da gravação pelo admin (ação disponível no Django Admin).

### Health check
`GET /health/` → `{"status": "ok"}`

### Tema visual "Aurora"
Paleta: marinho `#030A28`, índigo `#1F2C7A`, violeta `#4B2F8F`, orquídea `#8B3A9E`, névoa `#9ECFD0`, aqua `#2DE0D5`.
Todo o tema está em `static/css/main.css` (variáveis `--ca-*` e degradês `--g-*`); os templates herdam de `base/base.html`.
Fontes: Unbounded (títulos) e Manrope (texto), via Google Fonts.
