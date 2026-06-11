from django.apps import AppConfig


class SignalsDemoConfig(AppConfig):
    name = 'signals_demo'
    default_auto_field = 'django.db.models.BigAutoField'

    def ready(self):
        
        import signals_demo.signals  
