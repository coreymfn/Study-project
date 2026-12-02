from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_groups(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission

    config = {
        "Tutor": ["add_session", "change_session", "delete_session"],
        "Student": ["add_rsvp", "delete_rsvp", "add_note", "change_note", "delete_note"],
        "Moderator": ["delete_session"],
    }
    for name, codenames in config.items():
        group, _ = Group.objects.get_or_create(name=name)
        group.permissions.set(Permission.objects.filter(codename__in=codenames))


class StudyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "Study"

    def ready(self):
        post_migrate.connect(create_groups, sender=self)