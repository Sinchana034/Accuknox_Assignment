"""
signals.py — Proof-of-concept receivers for all three signal questions.

Each receiver is clearly labelled with the question it answers.
They are all connected to the post_save signal of DemoUser so the
management commands only need to call DemoUser.save() to trigger them.
"""

import threading
import time

from django.db import connection, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import DemoUser



@receiver(post_save, sender=DemoUser, dispatch_uid='q1_sync_receiver')
def q1_sync_proof_receiver(sender, instance, created, **kwargs):
    """
    Q1: Sleeps for 2 seconds to prove the caller blocks until this finishes.
    If signals were asynchronous the caller's total time would be ~0 s, not ~2 s.
    """
    print(f"\n  [Q1 Receiver] Starting — will sleep 2 seconds ...")
    time.sleep(2)
    print(f"  [Q1 Receiver] Done sleeping.")



q2_thread_info = {}


@receiver(post_save, sender=DemoUser, dispatch_uid='q2_thread_receiver')
def q2_thread_proof_receiver(sender, instance, created, **kwargs):
    """
    Q2: Records the current thread identity inside the receiver.
    The management command compares this with its own thread id.
    """
    q2_thread_info['receiver_thread_id'] = threading.get_ident()
    q2_thread_info['receiver_thread_name'] = threading.current_thread().name
    print(f"\n  [Q2 Receiver] Thread id   : {q2_thread_info['receiver_thread_id']}")
    print(f"  [Q2 Receiver] Thread name : {q2_thread_info['receiver_thread_name']}")


q3_receiver_saw_user = False  

@receiver(post_save, sender=DemoUser, dispatch_uid='q3_transaction_receiver')
def q3_transaction_proof_receiver(sender, instance, created, **kwargs):
    """
    Q3 — Two proofs inside one receiver, gated by a flag on the instance.

    scenario == 'A': Raise an IntegrityError to force a rollback and let the
                     caller verify that the row was never committed.
    scenario == 'B': Query the DB for the just-saved row.  Finding it here
                     (before the outer transaction commits) proves both sides
                     share the same transaction/connection.
    """
    global q3_receiver_saw_user

    scenario = getattr(instance, '_q3_scenario', None)

    if scenario == 'A':
        print(f"\n  [Q3 Receiver / Scenario A] About to raise an exception ...")
        raise Exception(
            "Deliberate exception in receiver — this should roll back "
            "the entire transaction including the DemoUser.save()."
        )

    elif scenario == 'B':
        
        found = DemoUser.objects.filter(pk=instance.pk).exists()
        q3_receiver_saw_user = found
        print(
            f"\n  [Q3 Receiver / Scenario B] Can receiver see the new row "
            f"before the transaction commits? → {found}"
        )
