from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'

    # This runs when Django starts up
    def ready(self):
        import users.signals    # ← this loads the signals file