# lottery/management/commands/seed_data.py
import os
import django
from core.models import User, Ticket, Bet


import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils.timezone import now
from faker import Faker


class Command(BaseCommand):
    help = "Seed the database with test Users, Tickets, and Bets"

    def handle(self, *args, **kwargs):
        fake = Faker()
        self.stdout.write("Clean the data...")
        Bet.objects.all().delete()
        Ticket.objects.all().delete()
        User.objects.all().delete()
        self.stdout.write("Seeding data...")
        users = []
        for i in range(500):
            first_name = fake.first_name()
            last_name = fake.last_name()
            user = User.objects.create(
                user_code=f"USR{i+1:04d}",
                username=f"{first_name.lower()}{i+1}",
                email=f"{first_name.lower()}{i+1}@{fake.free_email_domain()}",
                first_name=first_name,
                last_name=last_name,
                role="player",
                kyc_verified=random.choice([True, False, False]),  # more unverified than verified
            )
            users.append(user)
        self.stdout.write(f"✅ Created {len(users)} users")

        # --- Create Tickets ---
        tickets = []
        for user in users:
            for j in range(10):  # 3 tickets each
                ticket = Ticket.objects.create(
                    user=user,
                    ticket_number=f"TKT{user.id}{j+1:03d}",
                    game_name=random.choice(["Powerball", "MegaMillions", "EuroJackpot"]),
                    price=random.choice([2.0, 5.0, 10.0]),
                    status=random.choice(["active", "expired", "cancelled"]),
                    draw_date=now() + timedelta(days=random.randint(1, 10)),
                )
                tickets.append(ticket)
        self.stdout.write(f"✅ Created {len(tickets)} tickets")

        # --- Create Bets ---
        bets = []
        for ticket in tickets:
            for k in range(2):  # 2 bets per ticket
                bet = Bet.objects.create(
                    user=ticket.user,
                    ticket=ticket,
                    bet_amount=random.choice([5.0, 10.0, 20.0]),
                    win_amount=random.choice([50.0, 100.0, 200.0]),
                    status=random.choice(["pending", "won", "lost"]),
                    resolved_at=(
                        now() if random.choice([True, False]) else None
                    ),
                    placed_at=random.choice(["2025-08-27 09:14:20.000000", "2025-08-28 09:14:20.000000", "2025-08-29 09:14:20.000000"]),
                    created_at=random.choice(["2025-08-27 09:14:20.000000", "2025-08-28 09:14:20.000000", "2025-08-29 09:14:20.000000"]),
                    updated_at=random.choice(["2025-08-27 09:14:20.000000", "2025-08-28 09:14:20.000000", "2025-08-29 09:14:20.000000"]),
                )
                bets.append(bet)
        self.stdout.write(f"✅ Created {len(bets)} bets")

        self.stdout.write(self.style.SUCCESS("🎉 Seeding completed successfully!"))
