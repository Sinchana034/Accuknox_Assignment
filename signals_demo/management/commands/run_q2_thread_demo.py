"""
Management command: demonstrate Q2 — signals run in the SAME THREAD as the caller.

Run:  python manage.py run_q2_thread_demo

Expected output: caller thread id == receiver thread id.
"""

import threading

from django.core.management.base import BaseCommand

from signals_demo.models import DemoUser
from signals_demo.signals import q2_thread_info


class Command(BaseCommand):
    help = 'Q2 — Proves Django signals run in the same thread as the caller.'

    def handle(self, *args, **options):
        DemoUser.objects.filter(name='q2_test').delete()

        caller_thread_id = threading.get_ident()
        caller_thread_name = threading.current_thread().name

        self.stdout.write("\n" + "=" * 60)
        self.stdout.write("Q2: Do Django signals run in the same thread as the caller?")
        self.stdout.write("=" * 60)
        self.stdout.write(f"\n  [Caller] Thread id   : {caller_thread_id}")
        self.stdout.write(f"  [Caller] Thread name : {caller_thread_name}")
        self.stdout.write("\nFiring signal via DemoUser.save() ...\n")

       
        DemoUser.objects.create(name='q2_test')

        receiver_thread_id = q2_thread_info.get('receiver_thread_id')
        receiver_thread_name = q2_thread_info.get('receiver_thread_name')

        self.stdout.write("\n" + "-" * 60)
        self.stdout.write(f"  Caller   thread id : {caller_thread_id}")
        self.stdout.write(f"  Receiver thread id : {receiver_thread_id}")
        self.stdout.write("-" * 60)

        if caller_thread_id == receiver_thread_id:
            self.stdout.write(
                self.style.SUCCESS(
                    "CONCLUSION: Signals run in the SAME THREAD as the caller.\n"
                    "Both the caller and the receiver report the identical thread id."
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR(
                    "Thread ids differ — signals may have been dispatched "
                    "to a different thread."
                )
            )

        self.stdout.write("=" * 60 + "\n")
