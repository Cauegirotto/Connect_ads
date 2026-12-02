# ConnectAds — Marketplace de Divulgação Digital

> Plataforma que conecta **empresas** que querem divulgar produtos e serviços a **divulgadores** — micro influenciadores, macro influenciadores e gestores de tráfego — com pagamento retido até a entrega ser aprovada.

Projeto acadêmico (MVP) em **Django**. Foco: negócios locais contratando **micro influenciadores** de Instagram e TikTok.

🌐 **Site no ar:** **https://connectads.onrender.com**
<sub>Hospedagem gratuita: o primeiro acesso pode levar até 1 minuto para carregar. Os dados de demonstração são restaurados quando o servidor reinicia.</sub>

---

## O problema e a proposta

Pequenas empresas querem divulgar com criadores de conteúdo, mas têm medo de pagar e não receber, e não sabem se os números do influenciador são reais. Do outro lado, o divulgador quer garantia de que vai receber.

A ConnectAds resolve com:

- **Pagamento retido (escrow):** o valor sai da empresa quando ela aprova a proposta, mas só chega ao divulgador quando ela aprova a entrega.
- **Validação de audiência (insights):** o divulgador envia seus números e um print/gravação dos insights; o sistema sinaliza perfis suspeitos.
- **Transparência:** o divulgador vê o valor líquido (já descontada a taxa) antes de enviar a proposta.

---

## Fluxo principal

```
Empresa publica campanha
        ↓
Divulgador envia proposta (vê o valor líquido)
        ↓
Empresa aprova → valor + taxa ficam RETIDOS
        ↓
Divulgador envia a entrega (link + prints)
        ↓
Empresa aprova → divulgador recebe   |   Empresa recusa → estorno integral
        ↓
Avaliação mútua (reputação)
```

---

## Funcionalidades

**Empresas**
- Cadastro e perfil da empresa
- Criar, publicar, editar, destacar e cancelar campanhas
- Receber, aprovar e recusar propostas; ver os insights do divulgador
- Revisar entregas (aprovar, recusar, pedir ajustes) e avaliar o divulgador
- **Adicionar crédito** por Pix ou cartão em até 12x sem juros *(tela de demonstração)*
- Planos Free, Essential e Deluxe Plus

**Divulgadores** (Micro Influenciador, Macro Influenciador, Gestor de Tráfego)
- Perfil com redes sociais, nicho e preço médio
- Validação de insights com selo de verificado
- Buscar campanhas com filtros e enviar propostas
- Enviar entregas e avaliar a empresa
- **Área de saque** com as campanhas aprovadas e saque via Pix *(tela de demonstração)*

**Plataforma**
- Carteira virtual com histórico de transações
- Comissão progressiva cobrada dos dois lados
- Notificações internas e mensagens por proposta
- Painéis por papel (empresa, divulgador, admin) e Django Admin
- Tema visual próprio ("Aurora"), responsivo

---

## Regras de negócio

**Comissão progressiva** (aplicada à empresa e ao divulgador), por campanhas publicadas no mês:

| Campanhas no mês | Taxa por lado |
|---|---|
| 1–3 | 10% |
| 4–6 | 8% |
| 7–10 | 6% |
| 11+ | 4% |

Exemplo — campanha de R$ 100 com taxa de 10%: a empresa paga **R$ 110**, o divulgador recebe **R$ 90** e a plataforma fica com **R$ 20**.

**Planos para empresas**

| Plano | Preço/mês | Campanhas/mês | Destacar campanha | Divulgadores verificados |
|---|---|---|---|---|
| Free | R$ 0 | 4 | — | — |
| Essential | R$ 69,90 | 12 | ✓ | ✓ |
| Deluxe Plus | R$ 149,90 | Ilimitadas | ✓ | ✓ |

**Validação de insights** — o perfil é marcado como suspeito se: engajamento < 0,5% ou > 20%; taxa declarada difere mais de 5 p.p. da calculada; seguidores diferem mais de 10% do perfil; visualizações acima de 10× os seguidores; ou não há print/gravação. Caso contrário, recebe o selo de verificado.
*Limitação:* a análise usa números declarados; detecção real exigiria a API das redes sociais.

---

## Tecnologias

| | |
|---|---|
| Back-end | Python 3.13, Django 6.1 |
| Front-end | Templates Django, Bootstrap 5.3, Bootstrap Icons, fontes Unbounded e Manrope |
| Banco | SQLite (desenvolvimento) · PostgreSQL no Supabase (produção) |
| Deploy | Render (gunicorn + Whitenoise) |
| Testes | Django TestCase / pytest-django — 36 testes |

---

## Como rodar localmente (Windows / PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Acesse **http://127.0.0.1:8000** · Admin em **/admin/**.
Atalho: `setup.bat` faz tudo isso (apaga e recria o banco local).

> Se o `activate` for bloqueado: `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Usuários de demonstração

Criados pelo comando `seed`. Senha local: `teste12345`. No site publicado a senha é outra (definida no deploy) e é informada na apresentação.

| Papel | E-mail |
|---|---|
| Admin | admin@connectads.com |
| Empresa — Mabeco Alimentação Natural Pet (Essential) | mabeco@conectads.com |
| Empresa — Estetic Face Pelotas (Deluxe Plus) | esteticface@conectads.com |
| Empresa — TechStore Brasil (Essential) | empresa1@conectads.com |
| Empresa — FitLife Suplementos (Free) | empresa2@conectads.com |
| Micro Influenciador | micro@conectads.com |
| Macro Influenciador | macro@conectads.com |
| Gestor de Tráfego | gestor@conectads.com |

Mabeco (Marília/SP) e Estetic Face (Pelotas/RS) são negócios reais usados como exemplo, com dados públicos (nome, cidade e perfil do Instagram).

### Testes

```powershell
python manage.py test tests
```

---

## Deploy

Configurado para **Render + Supabase** (plano gratuito): `render.yaml`, `build.sh` e `settings.py` já leem as variáveis de produção.
Passo a passo completo em **[DEPLOY.md](DEPLOY.md)**.

---

## Estrutura

```
connectads/        configurações (settings, urls, wsgi)
core/              home, decorators de permissão, seed, filtro |brl
accounts/          usuário customizado (login por e-mail, papéis)
companies/         perfil da empresa
promoters/         perfil do divulgador
campaigns/         campanhas e categorias
proposals/         propostas
deliveries/        entregas
payments/          carteira, pagamentos retidos, crédito e saque
plans/             planos e comissão progressiva
insights/          validação de audiência
reviews/           avaliações e reputação
notifications/     notificações internas
messaging/         mensagens e disputas
dashboard/         painéis por papel
templates/  static/  tests/
```

Regras de negócio ficam nos `services.py` de cada app; efeitos de mudança de status (reter, liberar, estornar, notificar) ficam em `signals.py`.

---

## Limitações do MVP

- Pagamentos, crédito, saque e assinatura de planos são **simulados** (sem gateway real).
- Validação de insights por heurística sobre dados declarados.
- Chat sem tempo real; sem e-mail transacional; sem paginação.
- No plano gratuito do Render, uploads somem quando o servidor reinicia.

## Próximos passos

- Gateway real com split de pagamento (Mercado Pago, Pagar.me ou Stripe) e KYC
- Página de descoberta de divulgadores com filtros por cidade, nicho, seguidores e engajamento
- Integração com as APIs do Instagram/TikTok para validar insights automaticamente
- Ações de aprovar/recusar via POST, rate limiting, termos de uso e LGPD
- API REST e aplicativo mobile
