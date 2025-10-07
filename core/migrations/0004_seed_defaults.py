# core/migrations/0002_seed_defaults.py
from django.db import migrations

def seed_defaults(apps, schema_editor):
    """
    Keep this migration LIGHT and idempotent.
    Only create minimal, safe defaults required for the app to start.
    """
    try:
        # Example: ensure at least one user role/flag exists, etc.
        # Adjust to your actual models or leave empty if not needed.
        # User = apps.get_model("core", "User")
        # if not User.objects.filter(username="system").exists():
        #     u = User(username="system", email="system@example.com")
        #     u.set_password("change-me")  # Only if your historical model supports it
        #     u.save()
        pass
    except Exception:
        # Never let demo-data break migrations
        pass

def unseed_defaults(apps, schema_editor):
    # Keep reverse light or no-op
    pass

class Migration(migrations.Migration):
    dependencies = [
        ("core", "0003_rename_potential_win_bet_win_amount"),
    ]
    operations = [
        migrations.RunPython(seed_defaults, unseed_defaults),
    ]