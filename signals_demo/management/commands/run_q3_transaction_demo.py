"""
Management command: demonstrate Q3 — signals run in the SAME DB TRANSACTION
as the caller.

Run:  python manage.py run_q3_transaction_demo

Two scenarios are demonstrated:

  Scenario A — Rollback proof
    * We wrap DemoUser.save() in an atomic block.
    * The receiver raises an exception, which causes Django to roll back
      the entire transaction — including the row that was just saved.
    * After the block, we verify the row does NOT exist in the DB.
    * If signals ran in a SEPARATE transaction, the row would still be there.

  Scenario B — Shared connection proof
    * We call DemoUser.save() normally (no explicit atomic block, but Django
      wraps each save in an implicit transaction by default).
    * Inside the receiver we query for the newly-saved row.
    * Finding it proves the receiver shares the same DB connection/transaction
      and can see changes made by the caller that have not been committed yet
      to any other connection.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from signals_demo.models import DemoUser
from signals_demo import signals as sig_module


class Command(BaseCommand):
    help = 'Q3 — Proves Django signals run in the same DB transaction as the caller.'

    def handle(self, *args, **options):
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(
            "Q3: Do Django signals run in the same DB transaction as the caller?"
        )
        self.stdout.write("=" * 60)

        
        self.stdout.write("\n--- Scenario A: Rollback Proof ---\n")
        DemoUser.objects.filter(name='q3_scenario_a').delete()

        try:
            with transaction.atomic():
                user = DemoUser(name='q3_scenario_a')
                
                user._q3_scenario = 'A'
                user.save()   
        except Exception as e:
            self.stdout.write(f"\n  [Caller] Caught exception: {e}")

        row_exists = DemoUser.objects.filter(name='q3_scenario_a').exists()
        self.stdout.write(
            f"\n  [Caller] Does the row exist after the rolled-back transaction? "
            f"→ {row_exists}"
        )

        if not row_exists:
            self.stdout.write(
                self.style.SUCCESS(
                    "\n  Scenario A PASSED: The receiver's exception rolled back\n"
                    "  the entire transaction, including the DemoUser.save().\n"
                    "  This is only possible if both share the SAME transaction."
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR(
                    "\n  Scenario A FAILED: Row still exists after rollback."
                )
            )

        self.stdout.write("\n--- Scenario B: Shared Connection Proof ---\n")
        DemoUser.objects.filter(name='q3_scenario_b').delete()
        sig_module.q3_receiver_saw_user = False

        user_b = DemoUser(name='q3_scenario_b')
        user_b._q3_scenario = 'B'
        user_b.save()  

        self.stdout.write(
            f"\n  [Caller] Did the receiver see the row mid-transaction? "
            f"→ {sig_module.q3_receiver_saw_user}"
        )

        if sig_module.q3_receiver_saw_user:
            self.stdout.write(
                self.style.SUCCESS(
                    "\n  Scenario B PASSED: The receiver queried the DB and found\n"
                    "  the row before the outer code finished, proving they share\n"
                    "  the same DB connection / transaction."
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR("\n  Scenario B FAILED: Receiver did not see the row.")
            )

        self.stdout.write("\n" + "=" * 60 + "\n")
