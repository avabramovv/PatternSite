from django.db.models.signals import m2m_changed
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

User = get_user_model()

TARGET_GROUPS = {"Students", "Teachers"}  

def user_groups_changed(sender, instance, action, reverse, pk_set, **kwargs):
    """
    Автоматически включает is_staff=True,
    если пользователя добавили в одну из целевых групп.
    """
    if action == "post_add" and not reverse:
        # проверяем, есть ли среди добавленных целевые группы
        if Group.objects.filter(pk__in=pk_set, name__in=TARGET_GROUPS).exists():
            if not instance.is_staff:
                instance.is_staff = True
                instance.save(update_fields=["is_staff"])

# регистрируем сигнал
m2m_changed.connect(user_groups_changed, sender=User.groups.through)