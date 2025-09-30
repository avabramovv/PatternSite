from django.apps import AppConfig
from django.contrib.admin.apps import AdminConfig

class MyAdminConfig(AdminConfig):
    default_site = 'patterns_app.admin_site.MyAdminSite'

class PatternsAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'patterns_app'
    verbose_name = "Сайт по паттернам"
    icon = "fa fa-square-poll-vertical"
    divider_title = "Контент"  

    def ready(self):
        import patterns_app.signals
