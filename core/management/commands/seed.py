"""
core/management/commands/seed.py — Dados de desenvolvimento.
"""
import os
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils.text import slugify


class Command(BaseCommand):
    help = "Seed de dados para desenvolvimento"
    # Em produção, defina SEED_PASSWORD no Render para não usar a senha padrão.
    SENHA = os.environ.get("SEED_PASSWORD", "teste12345")

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("=== SEED — apenas para desenvolvimento ==="))
        self._create_plans()
        self._create_categories()
        self._create_superuser()
        companies = self._create_companies()
        promoters = self._create_promoters()
        campaigns = self._create_campaigns(companies)
        proposals = self._create_proposals(campaigns, promoters)
        self._create_deliveries(proposals)
        self.stdout.write(self.style.SUCCESS("✅ Seed concluído!"))
        self._print_credentials()

    def _create_plans(self):
        from plans.models import Plan
        plans_data = [
            {"name": "Free", "plan_type": "free", "price": Decimal("0.00"),
             "max_campaigns": 4, "can_see_insights": True,
             "can_feature_campaigns": False, "access_verified_influencers": False},
            {"name": "Essential", "plan_type": "essential", "price": Decimal("69.90"),
             "max_campaigns": 12, "can_see_insights": True,
             "can_feature_campaigns": True, "access_verified_influencers": True},
            {"name": "Deluxe Plus", "plan_type": "deluxe", "price": Decimal("149.90"),
             "max_campaigns": None, "can_see_insights": True,
             "can_feature_campaigns": True, "access_verified_influencers": True},
        ]
        for data in plans_data:
            Plan.objects.get_or_create(plan_type=data["plan_type"], defaults=data)
        self.stdout.write("  💎 Planos criados")

    def _create_categories(self):
        from campaigns.models import CampaignCategory
        cats = ["Moda", "Tecnologia", "Saúde e Bem-estar", "Alimentação",
                "Educação", "Beleza", "Finanças", "Esportes", "Casa e Decoração", "Games", "Pet"]
        for name in cats:
            CampaignCategory.objects.get_or_create(
                slug=slugify(name), defaults={"name": name, "is_active": True}
            )
        self.stdout.write("  📂 Categorias criadas")

    def _create_superuser(self):
        from accounts.models import User
        user, created = User.objects.get_or_create(
            email="admin@connectads.com",
            defaults={"full_name": "Admin ConnectAds", "role": User.Role.ADMIN,
                      "is_staff": True, "is_superuser": True, "is_verified": True},
        )
        if created:
            user.set_password(self.SENHA)
            user.save()
        self.stdout.write("  👤 Admin criado")

    def _create_companies(self):
        from accounts.models import User
        from companies.models import CompanyProfile
        from plans.models import Plan, CompanySubscription

        data = [
            {"email": "empresa1@conectads.com", "full_name": "Ana Paula - TechStore",
             "company_name": "TechStore Brasil", "segment": "Tecnologia",
             "description": "Loja de eletrônicos e gadgets", "city": "São Paulo", "state": "SP",
             "plan": "essential"},
            {"email": "empresa2@conectads.com", "full_name": "Carlos - FitLife",
             "company_name": "FitLife Suplementos", "segment": "Saúde e Bem-estar",
             "description": "Suplementos naturais para atletas", "city": "Curitiba", "state": "PR",
             "plan": "free"},
            {"email": "mabeco@conectads.com", "full_name": "Mabeco",
             "company_name": "Mabeco Alimentação Natural Pet", "segment": "Pet",
             "description": "Alimentação natural, equilibrada e cheia de sabor para cães. "
                            "Instagram: @mabeco.an (4,4 mil seguidores).",
             "city": "Marília", "state": "SP", "plan": "essential"},
            {"email": "esteticface@conectads.com", "full_name": "Estetic Face",
             "company_name": "Estetic Face Pelotas", "segment": "Beleza",
             "description": "Clínica médica especializada em procedimentos faciais. "
                            "Instagram: @esteticface.pelotas (10,9 mil seguidores).",
             "website": "https://esteticface.com.br",
             "city": "Pelotas", "state": "RS", "plan": "deluxe"},
        ]

        profiles = []
        for d in data:
            user, created = User.objects.get_or_create(
                email=d["email"],
                defaults={"full_name": d["full_name"], "role": User.Role.COMPANY, "is_verified": True},
            )
            if created:
                user.set_password(self.SENHA)
                user.save()
            profile, _ = CompanyProfile.objects.get_or_create(
                user=user,
                defaults={"company_name": d["company_name"], "segment": d["segment"],
                          "description": d["description"], "city": d["city"],
                          "state": d["state"], "website": d.get("website", ""),
                          "is_verified": True},
            )
            # Assign plan
            plan = Plan.objects.filter(plan_type=d["plan"]).first()
            if plan:
                CompanySubscription.objects.get_or_create(
                    company=profile, defaults={"plan": plan}
                )
            profiles.append(profile)
        self.stdout.write("  🏢 Empresas criadas")
        return profiles

    def _create_promoters(self):
        from accounts.models import User
        from promoters.models import PromoterProfile

        data = [
            {"email": "gestor@conectads.com", "full_name": "Roberto Lima",
             "promoter_type": "traffic_manager",
             "bio": "Gestor de tráfego com 5 anos de experiência em campanhas de performance.",
             "niche": "E-commerce", "city": "Belo Horizonte", "state": "MG",
             "average_price": Decimal("800.00"),
             "specialties": "Facebook Ads, Google Ads, TikTok Ads",
             "managed_budget": Decimal("50000.00")},
            {"email": "micro@conectads.com", "full_name": "Mariana Costa",
             "promoter_type": "micro_influencer",
             "bio": "Micro influenciadora de moda e lifestyle com alto engajamento.",
             "niche": "Moda", "city": "Rio de Janeiro", "state": "RJ",
             "average_price": Decimal("500.00"),
             "followers_count": 45000, "engagement_rate": Decimal("3.8"),
             "main_platform": "Instagram"},
            {"email": "macro@conectads.com", "full_name": "Lucas Ferreira",
             "promoter_type": "macro_influencer",
             "bio": "Macro influenciador de tecnologia e games.",
             "niche": "Tecnologia", "city": "São Paulo", "state": "SP",
             "average_price": Decimal("2000.00"),
             "followers_count": 350000, "engagement_rate": Decimal("2.1"),
             "main_platform": "YouTube"},
        ]

        profiles = []
        for d in data:
            user, created = User.objects.get_or_create(
                email=d["email"],
                defaults={"full_name": d["full_name"], "role": User.Role.PROMOTER, "is_verified": True},
            )
            if created:
                user.set_password(self.SENHA)
                user.save()
            extra = {k: v for k, v in d.items() if k not in
                     ("email", "full_name", "promoter_type", "bio", "niche", "city", "state", "average_price")}
            profile, _ = PromoterProfile.objects.get_or_create(
                user=user,
                defaults={"promoter_type": d["promoter_type"], "bio": d["bio"],
                          "niche": d["niche"], "city": d["city"], "state": d["state"],
                          "average_price": d["average_price"], **extra},
            )
            profiles.append(profile)
        self.stdout.write("  📣 Divulgadores criados")
        return profiles

    def _create_campaigns(self, companies):
        from campaigns.models import Campaign, CampaignCategory
        import datetime
        today = datetime.date.today()
        tech_cat = CampaignCategory.objects.filter(slug="tecnologia").first()
        health_cat = CampaignCategory.objects.filter(slug="saude-e-bem-estar").first()
        pet_cat = CampaignCategory.objects.filter(slug="pet").first()
        beauty_cat = CampaignCategory.objects.filter(slug="beleza").first()

        data = [
            {"company": companies[0], "name": "Lançamento Fone Bluetooth X10",
             "product_service": "Fone de Ouvido Bluetooth X10",
             "description": "Micro influenciadores para apresentar nosso fone X10.",
             "objective": "Gerar awareness e vendas", "promoter_type": "micro_influencer",
             "budget": Decimal("3000.00"), "budget_per_promoter": Decimal("500.00"),
             "promoters_needed": 6, "status": "open", "category": tech_cat, "is_featured": True},
            {"company": companies[0], "name": "Campanha Google Ads - Samsung",
             "product_service": "Samsung Galaxy S24",
             "description": "Gestores de tráfego para campanhas de conversão.",
             "objective": "Aumentar conversões", "promoter_type": "traffic_manager",
             "budget": Decimal("5000.00"), "budget_per_promoter": Decimal("2500.00"),
             "promoters_needed": 2, "status": "open", "category": tech_cat, "is_featured": False},
            {"company": companies[1], "name": "Divulgação Whey Protein Orgânico",
             "product_service": "Whey Protein FitLife",
             "description": "Micro influenciadores de saúde para divulgar nosso whey.",
             "objective": "Aumentar vendas", "promoter_type": "micro_influencer",
             "budget": Decimal("2000.00"), "budget_per_promoter": Decimal("300.00"),
             "promoters_needed": 6, "status": "open", "category": health_cat, "is_featured": False},
            {"company": companies[2], "name": "Alimentação natural para o seu pet",
             "product_service": "Refeições naturais Mabeco",
             "description": "Micro influenciadores pet (cães) de Marília e região para mostrar "
                            "a rotina com a alimentação natural Mabeco.",
             "objective": "Gerar reconhecimento local e novos clientes",
             "promoter_type": "micro_influencer",
             "budget": Decimal("1500.00"), "budget_per_promoter": Decimal("250.00"),
             "promoters_needed": 6, "status": "open", "category": pet_cat, "is_featured": True},
            {"company": companies[3], "name": "Procedimentos faciais — Estetic Face",
             "product_service": "Procedimentos faciais",
             "description": "Micro influenciadoras de beleza e autocuidado de Pelotas para "
                            "apresentar a clínica e a experiência de atendimento.",
             "objective": "Aumentar agendamentos de avaliação",
             "promoter_type": "micro_influencer",
             "budget": Decimal("4000.00"), "budget_per_promoter": Decimal("500.00"),
             "promoters_needed": 8, "status": "open", "category": beauty_cat, "is_featured": True},
        ]

        campaigns = []
        for d in data:
            campaign, _ = Campaign.objects.get_or_create(
                name=d["name"], company=d["company"],
                defaults={**{k: v for k, v in d.items() if k not in ("name", "company")},
                          "start_date": today,
                          "end_date": today + __import__("datetime").timedelta(days=30),
                          "rules": "O divulgador deve seguir as diretrizes da marca."},
            )
            campaigns.append(campaign)
        self.stdout.write("  📢 Campanhas criadas")
        return campaigns

    def _create_proposals(self, campaigns, promoters):
        from proposals.models import Proposal
        defs = [
            (campaigns[0], promoters[1], Decimal("500.00"), "Micro influenciadora de tech e lifestyle."),
            (campaigns[2], promoters[1], Decimal("300.00"), "Atuo no nicho de saúde há 3 anos."),
            (campaigns[1], promoters[0], Decimal("2000.00"), "Gestor certificado em e-commerce."),
        ]

        proposals_created = []
        for campaign, promoter, value, letter in defs:
            proposal, created = Proposal.objects.get_or_create(
                campaign=campaign, promoter=promoter,
                defaults={"cover_letter": letter, "proposed_value": value,
                          "estimated_delivery_days": 7,
                          "approach": "Seguirei as diretrizes da campanha.",
                          "status": Proposal.Status.SENT},
            )
            proposals_created.append(proposal)

        first = proposals_created[0]
        if first.status == Proposal.Status.SENT:
            first.approve()   # signal cria o pagamento retido

        self.stdout.write("  📝 Propostas criadas")
        return proposals_created

    def _create_deliveries(self, proposals):
        from deliveries.models import Delivery

        approved = next((p for p in proposals if p.status == "approved"), None)
        if not approved:
            return

        delivery, created = Delivery.objects.get_or_create(
            proposal=approved, title="Post no Instagram com stories e feed",
            defaults={"description": "Publiquei nos stories e feed com ótimo resultado.",
                      "delivery_link": "https://instagram.com/p/exemplo123",
                      "status": Delivery.Status.SUBMITTED},
        )
        self.stdout.write("  📦 Entregas criadas")

    def _print_credentials(self):
        self.stdout.write("\n" + "=" * 50)
        self.stdout.write(self.style.SUCCESS("Credenciais de acesso:"))
        creds = [
            ("Admin", "admin@connectads.com", self.SENHA),
            ("Empresa 1 - TechStore (Essential)", "empresa1@conectads.com", self.SENHA),
            ("Empresa 2 - FitLife (Free)", "empresa2@conectads.com", self.SENHA),
            ("Mabeco Alimentação Natural Pet (Essential)", "mabeco@conectads.com", self.SENHA),
            ("Estetic Face Pelotas (Deluxe Plus)", "esteticface@conectads.com", self.SENHA),
            ("Gestor de Tráfego", "gestor@conectads.com", self.SENHA),
            ("Micro Influenciador", "micro@conectads.com", self.SENHA),
            ("Macro Influenciador", "macro@conectads.com", self.SENHA),
        ]
        for label, email, pwd in creds:
            shown = pwd if pwd == "teste12345" else "(senha definida em SEED_PASSWORD)"
            self.stdout.write(f"  {label}: {email} / {shown}")
        self.stdout.write("=" * 50)
