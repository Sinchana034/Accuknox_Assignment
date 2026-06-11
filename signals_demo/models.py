from django.db import models


class DemoUser(models.Model):
    """Simple model used to trigger post_save signals in all three demos."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'signals_demo'

    def __str__(self):
        return self.name
