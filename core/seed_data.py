# lottery/management/commands/seed_data.py
import os
import django
from hackathon_ai_dashboard.core.models import User, Ticket, Bet


import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils.timezone import now


class Command(BaseCommand):
    help = "Seed the database with test Users, Tickets, and Bets"

    def handle(self, *args, **kwargs):
        self.stdout.write("Clean the data...")
        Bet.objects.all().delete()
        Ticket.objects.all().delete() 
        User.objects.all().delete() 
        self.stdout.write("Seeding fresh new data...")
        users = []
        for i in range(500):
            user, created = User.objects.update_or_create(
                email=f"user{i+1}@example.com",  # lookup field (unique)
                username = f"user{i+1}",
                user_code = f"USR{i+1:03d}",
                defaults={
                    "user_code": f"USR{i+1:03d}",
                    "username": f"user{i+1}",
                    "first_name": f"First{i+1}",
                    "last_name": f"Last{i+1}",
                    "role": "player",
                    "kyc_verified": bool(random.getrandbits(1)),
                }
            )
        users.append(user)  # no need for `or created`
        self.stdout.write(f"Created {len(users)} users")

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
        self.stdout.write(f"Created {len(tickets)} tickets")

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
        self.stdout.write(f"Created {len(bets)} bets")

        self.stdout.write(self.style.SUCCESS("Seeding completed successfully!"))
