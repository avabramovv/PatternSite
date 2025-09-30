from django.db import models
from tinymce.models import HTMLField
from django.db.models import Q

from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

class Category(models.Model):
    name = models.CharField(_("Название"), max_length=200, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name =  _("Категория")
        verbose_name_plural =  _("Категории")

class CommitStatus(models.Model):
    name = models.CharField(_("Название"), max_length=200, unique=True)
    code = models.CharField(_("Код"), max_length=200, unique=True)

    class Meta:
        verbose_name = _("Статус коммита")
        verbose_name_plural = _("Статусы коммитов")

# ----------Pattern---------------
class Pattern(models.Model):
    name = models.CharField(_("Название"), max_length=200)
    purpose = HTMLField(_("Описание"), null=True)
    about_catalog_page = models.TextField(_("Описание карточки паттерна"), null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("Категория"))
    tag = models.ManyToManyField("Tag", related_name="patterns", verbose_name=_("Теги"))
    similar_patterns = models.ManyToManyField("self", blank=True, verbose_name=_("Похожие паттерны"))
    about_ad_dis = models.TextField(_("Предисловие к плюсам/минусам паттерна"), null=True, blank=True)

    is_commit = models.BooleanField(default=False)
    commit_to = models.ForeignKey("self", on_delete=models.CASCADE, blank=True, null=True)
    commit_status = models.ForeignKey(CommitStatus, on_delete=models.SET_NULL, null=True, blank=True)

    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="updated_patterns", verbose_name=_("Кто изменил"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Дата изменения"))

    links = models.TextField(_("Ссылки на примеры"), null=True, blank=True)
    catalog_img_link = models.URLField(_("Изображение карточки паттерна"), blank=True, null=True,
     default="https://i.ibb.co.com/5W6wS8zW/default-img.png")
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["name"],
                condition=Q(is_commit=False),
                name="uniq_pattern_name_for_originals",
            ),
        ]

        verbose_name = _("Паттерн")
        verbose_name_plural = _("Паттерны")

    def __str__(self):
        return self.name
    
# Proxy-модель для отдельной вкладки Commits
class PatternCommit(Pattern):
    class Meta:
        proxy = True
        verbose_name = _("Коммит")
        verbose_name_plural = _("Коммиты")

class Tag(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("Тег")
        verbose_name_plural = _("Теги")

class Advantage(models.Model):
    about = models.TextField(_("Преимущество"), blank=True, null=True)
    pattern = models.ForeignKey(Pattern, on_delete=models.CASCADE)

    class Meta:
        verbose_name = _("Преимущество")
        verbose_name_plural = _("Преимущества")

class DisAdvantage(models.Model):
    about = models.TextField(_("Преимущество"), blank=True, null=True)
    pattern = models.ForeignKey(Pattern, on_delete=models.CASCADE)

    class Meta:
        verbose_name = _("Недостаток")
        verbose_name_plural = _("Недостатки")
    
class RealExample(models.Model):
    name = models.CharField(_("Название"), max_length=200)
    about = models.TextField(_("О чём код"))
    source_code = models.TextField(_("Код"))
    pattern = models.ForeignKey(Pattern, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("Пример реализации")
        verbose_name_plural = _("Примеры реализации")
