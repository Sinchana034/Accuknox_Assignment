"""
Management command: demonstrate Q1 — signals are SYNCHRONOUS.

Run:  python manage.py run_q1_sync_demo

Expected output: total elapsed time ≈ 2 s (the receiver's sleep),
proving the caller was blocked — i.e., signals run synchronously.
"""

import time

from django.core.management.base import BaseCommand

from signals_demo.models import DemoUser


class Command(BaseCommand):
    help = 'Q1 — Proves Django signals are executed synchronously.'

    def handle(self, *args, **options):
        
        DemoUser.objects.filter(name='q1_test').delete()

        self.stdout.write("\n" + "=" * 60)
        self.stdout.write("Q1: Are Django signals synchronous or asynchronous?")
        self.stdout.write("=" * 60)
        self.stdout.write(
            "\nCalling DemoUser.save() now.  The receiver will sleep 2 s.\n"
            "If signals were ASYNC, save() would return almost instantly.\n"
            "If signals are SYNC,  save() will block for ~2 s.\n"
        )

        start = time.time()

        
        DemoUser.objects.create(name='q1_test')

        elapsed = time.time() - start

        self.stdout.write(f"\n  [Caller] save() returned after {elapsed:.2f} seconds.")
        self.stdout.write("\n" + "-" * 60)

        if elapsed >= 1.8:
            self.stdout.write(
                self.style.SUCCESS(
                    "CONCLUSION: Signals are SYNCHRONOUS.\n"
                    "The caller was blocked for the entire duration of the "
                    "receiver's sleep, proving execution is inline / synchronous."
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR(
                    f"Unexpected: only {elapsed:.2f}s elapsed — "
                    "signals may have run asynchronously."
                )
            )

        self.stdout.write("=" * 60 + "\n")
