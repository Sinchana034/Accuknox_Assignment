# Assessment Submission

## Project Structure

```
accuknox_project/
├── manage.py
├── accuknox_project/          # Django project config
│   ├── __init__.py
│   └── settings.py
├── signals_demo/              # Django app — Q1, Q2, Q3
│   ├── __init__.py
│   ├── apps.py                # Connects signals via AppConfig.ready()
│   ├── models.py              # DemoUser model (trigger for all signals)
│   ├── signals.py             # All three signal receivers + proof logic
│   ├── migrations/
│   │   └── 0001_initial.py
│   └── management/commands/
│       ├── run_q1_sync_demo.py
│       ├── run_q2_thread_demo.py
│       └── run_q3_transaction_demo.py
└── custom_classes/
    └── rectangle.py           # Rectangle class (iterable)
```


# Topic 1 — Django Signals

# Q1: Are Django signals synchronous or asynchronous?

Answer: Synchronous.

By default,Django signals are executed synchronously.When an event occurs (like saving a model),the execution halts,triggers the signal receiver,waits for the receiver to finish executing, and then proceeds with the remaining code.

How it works (`signals_demo/signals.py` -> `q1_sync_proof_receiver`):

The receiver sleeps for 2 seconds.  The management command records wall-clock time around `DemoUser.save()`.  If signals were asynchronous, `save()` would return in milliseconds; instead it blocks for the full 2 s — proving synchronous execution.

output:

  [Q1 Receiver] Starting — will sleep 2 seconds ...
  [Q1 Receiver] Done sleeping.

  [Caller] save() returned after 2.00 seconds.

CONCLUSION: Signals are SYNCHRONOUS.


----------------------------------------------------------------

# Q2: Do Django signals run in the same thread as the caller?

Answer: Yes.

By default, Django signals run in the same thread as the caller. No new threads are created.

How it works (`signals_demo/signals.py` ->`q2_thread_proof_receiver`):

Both the management command (caller) and the receiver record `threading.get_ident()`.The two values are identical,conclusively showing they execute on the same OS thread.

output:

  [Caller]   Thread id : 140234567891234
  [Caller]   Thread name : MainThread

  [Q2 Receiver] Thread id   : 140234567891234   ← same
  [Q2 Receiver] Thread name : MainThread


  Caller   thread id : 140234567891234
  Receiver thread id : 140234567891234

CONCLUSION: Signals run in the SAME THREAD as the caller.

-------------------------------------------------------------------

# Q3: Do Django signals run in the same database transaction as the caller?

Answer: Yes, by default.

Yes,by default,Django signals run in the same database transaction as the caller.If the caller's block forces a transaction rollback,any modifications made by the signal handler to the database will also be rolled back.


Two scenarios are demonstrated:

Scenario A — Rollback proof  
`DemoUser.save()`is called inside `transaction.atomic()`. The receiver raises an exception, which causes Django to roll back the entire transaction,including the `INSERT` that triggered the signal.After the block, we confirmthe row does not exist in the database.If signals ran in a separate transaction the row would survive the rollback.

Scenario B — Shared connection proof  
The receiver queries `DemoUser.objects.filter(pk=instance.pk).exists()` before the outer code has finished.  It finds the row, which is only possible because both sides share the same DB connection and see each other's yet-to-be-committed writes.

output:

Q3: Do Django signals run in the same DB transaction as the caller?

--- Scenario A: Rollback Proof ---

  [Q3 Receiver / Scenario A] About to raise an exception ...
  [Caller] Caught exception: Deliberate exception in receiver ...

  [Caller] Does the row exist after the rolled-back transaction? → False

  Scenario A PASSED: The receiver's exception rolled back
  the entire transaction, including the DemoUser.save().

--- Scenario B: Shared Connection Proof ---

  Can receiver see the new row before the transaction commits? True

  [Caller] Did the receiver see the row mid-transaction? True

  Scenario B PASSED: The receiver queried the DB and found
  the row before the outer code finished.

```

---

## Topic 2 — Custom Classes in Python ##

Rectangle Class (`custom_classes/rectangle.py`)

Requirements met:

Key design choice: `__iter__` is implemented as a generator using`yield`.  This is the cleanest approach — no helper class needed, and the
iteration order is explicit and readable.

output:

Iterating over Rectangle(length=10, width=5):
  {'length': 10}
  {'width': 5}

Unpacking into a list:
  [{'length': 10}, {'width': 5}]

Code:

class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}

