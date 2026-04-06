"""
Management command: seed_data
Creates initial data for development: superuser, account, team, contacts.
"""

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Seed the database with sample data for development."

    def handle(self, *args, **options):
        from apps.accounts.models import Account, AccountMembership
        from apps.agents.models import Team, TeamMember, User
        from apps.contacts.models import Contact, Label
        from apps.conversations.models import CannedResponse, Conversation, Message

        self.stdout.write("Seeding database...")

        # ── Superuser ────────────────────────────────────────────
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@localhost",
                "display_name": "Administrador",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password("admin1234")
            admin.save()
            self.stdout.write(self.style.SUCCESS("  Created superuser: admin / admin1234"))
        else:
            self.stdout.write("  Superuser already exists.")

        # ── Account ──────────────────────────────────────────────
        account, _ = Account.objects.get_or_create(
            name="Acme Corp",
            defaults={"locale": "pt_BR"},
        )
        AccountMembership.objects.get_or_create(
            account=account, user=admin, defaults={"role": "administrator"},
        )

        # ── Agent ────────────────────────────────────────────────
        agent, created = User.objects.get_or_create(
            username="agent",
            defaults={
                "email": "agent@localhost",
                "display_name": "Agente Demo",
            },
        )
        if created:
            agent.set_password("agent1234")
            agent.save()
            self.stdout.write(self.style.SUCCESS("  Created agent: agent / agent1234"))
        AccountMembership.objects.get_or_create(
            account=account, user=agent, defaults={"role": "agent"},
        )

        # ── Team ─────────────────────────────────────────────────
        team, _ = Team.objects.get_or_create(
            account=account,
            name="Suporte",
            defaults={"description": "Equipe de suporte ao cliente"},
        )
        TeamMember.objects.get_or_create(team=team, user=admin)
        TeamMember.objects.get_or_create(team=team, user=agent)

        # ── Labels ───────────────────────────────────────────────
        for title, color in [("bug", "#e74c3c"), ("feature", "#2ecc71"), ("urgente", "#e67e22")]:
            Label.objects.get_or_create(account=account, title=title, defaults={"color": color})

        # ── Contacts ─────────────────────────────────────────────
        contacts = []
        for i, (name, email) in enumerate(
            [
                ("João Silva", "joao@example.com"),
                ("Maria Souza", "maria@example.com"),
                ("Carlos Lima", "carlos@example.com"),
            ],
            start=1,
        ):
            c, _ = Contact.objects.get_or_create(
                account=account,
                email=email,
                defaults={
                    "name": name,
                    "phone": f"+5511900000{i:02d}",
                    "city": "São Paulo",
                    "country": "BR",
                },
            )
            contacts.append(c)

        # ── Conversations & Messages ─────────────────────────────
        for contact in contacts:
            conv, created = Conversation.objects.get_or_create(
                account=account,
                contact=contact,
                defaults={
                    "assignee": agent,
                    "team": team,
                    "status": Conversation.Status.OPEN,
                    "subject": f"Conversa com {contact.name}",
                },
            )
            if created:
                Message.objects.create(
                    conversation=conv,
                    contact=contact,
                    message_type=Message.MessageType.INCOMING,
                    content=f"Olá, preciso de ajuda!",
                )
                Message.objects.create(
                    conversation=conv,
                    sender=agent,
                    message_type=Message.MessageType.OUTGOING,
                    content="Olá! Como posso ajudá-lo?",
                )

        # ── Canned Responses ─────────────────────────────────────
        for code, text in [
            ("greeting", "Olá! Seja bem-vindo ao nosso suporte. Como posso ajudá-lo?"),
            ("thanks", "Obrigado pelo contato! Ficamos à disposição."),
            ("resolved", "Fico feliz que a questão foi resolvida. Posso ajudar em algo mais?"),
        ]:
            CannedResponse.objects.get_or_create(
                account=account, short_code=code, defaults={"content": text},
            )

        self.stdout.write(self.style.SUCCESS("Seed complete!"))
