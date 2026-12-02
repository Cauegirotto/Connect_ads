# CLAUDE.md — ConnectAds

## Contexto
ConnectAds é um marketplace Django que conecta **empresas** (anunciantes) a **divulgadores** (Gestor de Tráfego, Micro Influenciador, Macro Influenciador). Projeto acadêmico/MVP, rodado localmente no Windows com VS Code. Foco do feedback de empresa: **micro influenciador** (Instagram e TikTok). "Pessoa Comum" foi removida de tudo — não reintroduzir.

## Perfil do usuário
Prefere código pronto para copiar e colar, passo a passo curto, PowerShell/Windows. Tom informal, português do Brasil. Visual deve ser "de empresa grande": bonito, futurista, nada exagerado.

## Stack e execução
- Django (usuário tem 6.1, Python 3.13; código alvo 5+), SQLite em dev (PostgreSQL planejado), python-decouple, Bootstrap 5.3 CDN, Bootstrap Icons, fontes Unbounded + Manrope.
- User customizado: `accounts.User` (login por e-mail; papéis company/promoter/admin).
- Primeiros passos (PowerShell):
  ```
  python -m venv venv
  .\venv\Scripts\activate        # se bloquear: Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
  pip install -r requirements.txt   # Pillow: --only-binary=:all: se falhar
  python manage.py makemigrations
  python manage.py migrate
  python manage.py seed
  python manage.py runserver
  ```
  Atalho: `setup.bat`. Testes: `python manage.py test tests`. Health: `/health/`.
- Migrations **agora versionadas** (desde a v8, por causa do deploy com Supabase). Ao mudar models: `makemigrations` e commitar o arquivo gerado. Não apagar migrations já aplicadas no Supabase.
- Logins do seed (senha `teste12345`, só dev): admin@connectads.com, empresa1@conectads.com (Essential), empresa2@conectads.com (Free), mabeco@conectads.com (Mabeco Alimentação Natural Pet, Marília/SP, Essential), esteticface@conectads.com (Estetic Face Pelotas, RS, Deluxe Plus), gestor@, micro@, macro@conectads.com. Mabeco e Estetic Face são empresas reais usadas como demonstração (dados públicos: nome, cidade, @ do Instagram, site).

## Apps
accounts, core (decorators, seed, home), companies, promoters, campaigns, proposals, deliveries, payments, reviews, notifications, messaging, dashboards, plans, insights. Regras de negócio ficam em `services.py`; signals com `pre_save` guardando `_old_status` para efeitos só nas transições.

## Regras de negócio
- **Escrow simulado**: proposta aprovada → retém `company_total` (bruto + taxa da empresa); entrega aprovada → divulgador recebe líquido (bruto − taxa dele), plataforma contabiliza as duas taxas; entrega rejeitada → reembolso integral. Depósito simulado automático se faltar saldo.
- **Comissão progressiva por lado**, por campanhas publicadas no mês: 1–3 = 10%, 4–6 = 8%, 7–10 = 6%, 11+ = 4%. Ex.: R$100 @10% → empresa paga 110, divulgador recebe 90, plataforma 20.
- **Planos**: Free R$0 (4 campanhas/mês), Essential R$69,90 (12), Deluxe Plus R$149,90 (ilimitadas). Todos veem insights; destacar campanha e acesso a verificados só em planos pagos. Contador mensal zera via `refresh_period`. Assinatura é simulada.
- **Insights** (heurística sobre dados declarados, não detecção real): suspeito se engajamento <0,5% ou >20%, taxa declarada difere >5 p.p. do calculado, seguidores diferem >10% do perfil, views >10× seguidores, ou sem evidência (print/gravação de tela). Caso contrário aprova automaticamente e marca `is_verified=True`.

## Tema visual "Aurora"
Variáveis `--ca-*` e gradientes `--g-*` em `static/css/main.css`; paleta aqua/mist/orchid/violeta-índigo sobre azul-marinho profundo, cards de vidro, overrides dark do Bootstrap, hero com 4 pills. Hex oficiais da paleta não foram fornecidos (usei as cores visuais da imagem).

## Estado honesto
v8 foi executada (Python 3.13 + Django 6.1.3): check, makemigrations, migrate e seed OK; `python manage.py test tests` → 36/36 OK. Corrigido: defaults `0.00` (float) em DecimalField → `Decimal("0.00")` (quebrava o escrow) e saída UTF-8 no `manage.py` (emoji do seed quebrava no console do Windows). Telas revisadas (ver pendência 2).

## Pendências
1. ~~Rodar setup e testes~~ (feito na v8: 36/36).
2. ~~Verificar telas~~ (v8: 38 URLs × 7 papéis sem erro 500; revisão visual de empresa e divulgador feita).
3. Validar o fluxo completo (campanha → proposta → escrow → entrega → liberação → avaliação).
4. Página de descoberta de divulgadores com filtros (seguidores/engajamento/nicho) e exibir `follower_badge` (Nano <10k, Micro <100k, Macro).
5. Templates faltando: received_reviews.html, reputation_box.html, payment_detail.html.
6. Views de disputa; ação de revisão admin para insights suspeitos.
7. ~~Rótulo da carteira~~ (agora mostra Total recebido/Total investido calculado).
8. Sem API REST (DRF+JWT oferecido), e-mail transacional, paginação, rate limit.
9. Consolidar README; converter diagramas ASCII em Mermaid/PlantUML em `/docs`.

## Deploy (v8)
Render (web, plano free) + Supabase (Postgres, Session pooler). Arquivos: `render.yaml`, `build.sh` (collectstatic → migrate → seed), guia em `DEPLOY.md`. Variáveis: `DATABASE_URL`, `SECRET_KEY` (gerada), `DEBUG=False`, `SERVE_MEDIA=True`, `SEED_PASSWORD`. `settings.py` usa dj-database-url (SQLite sem `DATABASE_URL`), Whitenoise, `RENDER_EXTERNAL_HOSTNAME` em ALLOWED_HOSTS/CSRF_TRUSTED_ORIGINS e `SECURE_PROXY_SSL_HEADER`.

## Pagamento (telas de demonstração)
- Empresa: `/pagamentos/adicionar-credito/` (Pix ou cartão até 12x sem juros). Divulgador: `/pagamentos/saque/` (lista campanhas com pagamento liberado + saque via Pix).
- Os campos NÃO têm `name` e o submit só abre um modal "Versão de demonstração": nenhum dado sai do navegador. Integração real (Mercado Pago/Stripe/Pagar.me) fica para depois.

## Convenções da v8
- Dinheiro em template: use `{{ valor|brl }}` (filtro builtin em `core/templatetags/money.py`, gera `R$ 3.000,00`). Não escreva `R$ {{ x }}`.
- Botão Voltar global em `base/base.html` (`.js-back` em `main.js`: volta no histórico se veio do próprio site, senão vai pro painel/home). Não esconder nem duplicar.
- CSS/JS com `?v=8` no `base.html`: aumente o número ao mudar `main.css`/`main.js`.
- `core/apps.py` sobrescreve `BLANK_CHOICE_LABEL` (Django 6.1 não traduz).
- Ações de aprovar/recusar proposta e entrega ainda são links GET (deveriam ser POST com CSRF).

## Histórico
v1 base → v2 completo → v3 com migrations → v4 corrigido → v5 sem Pessoa Comum → v6 planos + insights + escrow + comissão progressiva → v7 tema Aurora.
