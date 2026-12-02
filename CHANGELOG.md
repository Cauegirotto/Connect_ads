# Histórico de versões — ConnectAds

 v8.0.0 — Revisão final, pagamentos (demo) e deploy
- Projeto executado e testado de ponta a ponta: 36/36 testes passando
- Corrigido erro Decimal/float na carteira que quebrava o pagamento retido
- Corrigido seed quebrando no console do Windows (emojis)
- Valores em reais no padrão brasileiro (R$ 3.000,00) em todo o site
- Telas revisadas por papel: rodapé, selo de destaque, textos em português
- Empresas Mabeco (Marília/SP) e Estetic Face (Pelotas/RS) no seed
- Tela de adicionar crédito (Pix ou cartão até 12x sem juros) — demonstração
- Área de saque do divulgador com campanhas aprovadas — demonstração
- Botão Voltar em todas as páginas
- Empresa pode avaliar o divulgador; bloqueio de entrega duplicada
- Deploy configurado para Render + Supabase (render.yaml, build.sh, DEPLOY.md)

 v7.0.0 — Tema visual "Aurora"
- Nova identidade visual: azul-marinho, aqua, orquídea e violeta, cards de vidro
- Fontes Unbounded e Manrope; nova página inicial

 v6.0.0 — Planos, comissão nos dois lados e insights
- Planos Free, Essential e Deluxe Plus
- Comissão progressiva (10% → 4%) cobrada da empresa e do divulgador
- Pagamento retido estilo escrow com estorno em caso de recusa
- Validação de insights de influenciadores com selo de verificado

 Alterações realizadas no projeto

 v5.0.0 — Remoção de Pessoa Comum e foco em Micro Influenciador
- Removido o tipo de divulgador "Pessoa Comum" de todo o projeto
- Adicionado tipo "Micro Influenciador" (10k–100k seguidores)
- Adicionado tipo "Macro Influenciador" (100k+ seguidores)
- Atualizada página inicial com foco em micro influenciadores
- Atualizado seed com novos usuários de teste
- Adicionado badge de seguidores (Nano, Micro, Macro)
- Atualizados todos os testes automatizados

 v4.0.0 — Correção do payments/services.py
- Corrigido arquivo payments/services.py que estava vazio
- Restauradas as classes: WalletService, PaymentService,
  NotificationService, ReputationService

v3.0.0 — Migrations criadas
- Criadas as pastas migrations em todos os apps
- Criado 0001_initial.py para cada app
- Corrigidas dependências entre migrations

 v2.0.0 — Fluxo completo do MVP
- Views, URLs e templates para todos os apps
- Sistema de autenticação completo
- Dashboard por papel (empresa, divulgador, admin)
- Sistema de propostas com proteção de duplicatas
- Sistema de entregas com aprovação
- Pagamento simulado com carteira virtual
- Avaliações mútuas com reputação
- Notificações internas com contador na navbar
- Sistema de mensagens entre empresa e divulgador
- Seed de dados para desenvolvimento
- Testes automatizados

v1.0.0 — Base técnica do projeto
- Estrutura inicial do projeto Django
- 12 apps criados: accounts, companies, promoters,
  campaigns, proposals, deliveries, payments, reviews,
  notifications, messaging, dashboard, core
- Models completos com relacionamentos
- Admin configurado para todos os apps
- Services: PaymentService, WalletService,
  NotificationService, ReputationService
- Signals automáticos para propostas e entregas
- Arquivo .env.example
- requirements.txt




ARQUITETURA

- Python 3.12
- Django 6.1
- SQLite (desenvolvimento) → PostgreSQL (produção)
- Bootstrap 5.3 via CDN
- Bootstrap Icons via CDN




 COMANDOS

1. Criar ambiente virtual:
   python -m venv venv

2. Ativar ambiente virtual (Windows):
   .\venv\Scripts\activate

3. Instalar dependências:
   pip install -r requirements.txt

4. Configurar variáveis de ambiente:
   copy .env.example .env

5. Rodar migrations:
   python manage.py migrate

6. Popular banco com dados de teste:
   python manage.py seed

7. Iniciar servidor:
   python manage.py runserver





   Porta

Servidor local:  http://127.0.0.1:8000
Admin Django:    http://127.0.0.1:8000/admin
Health Check:    http://127.0.0.1:8000/health



Env.example
Variáveis de ambiente (.env.example)

SECRET_KEY=your-very-secret-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
PLATFORM_NAME=ConnectAds
PLATFORM_EMAIL=contato@connectads.com.br
PLATFORM_COMMISSION_RATE=0.10
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
MEDIA_URL=/media/
STATIC_URL=/static/




Health 


python
from django.http import JsonResponse

def health(request):
    return JsonResponse({"status": "ok", "version": "5.0.0"})

E adicione na lista de urlpatterns:

python
path("health/", health, name="health"),




Persistência do SQLite

Desenvolvimento:
- Banco: SQLite
- Arquivo: db.sqlite3 (gerado automaticamente)
- Não versionar (está no .gitignore)

Backup: copie o arquivo db.sqlite3

Reset completo:
  del db.sqlite3
  python manage.py migrate
  python manage.py seed

Produção:
- Trocar para PostgreSQL
- Descomentar DATABASE_URL no .env
- Instalar psycopg2-binary
