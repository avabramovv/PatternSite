from django.contrib import admin, messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import path, reverse
from django.utils.html import format_html
from django.views import View
from django.forms import forms, Textarea
from django.db import models, transaction
from django.contrib.admin.utils import unquote
from django.core.exceptions import ValidationError

from tinymce.widgets import TinyMCE

from ..models import Category,\
Pattern, PatternCommit, Tag, Advantage, DisAdvantage, RealExample, CommitStatus

from ..helpers import is_student, is_teacher, is_commit_owner

from .inlines_admin import RealExampleInline, AdvantageInline, DisAdvantageInline
from django.forms.models import model_to_dict

WAIT = "wait"

def _fields_for_inline_model(model):
    if model is Advantage or model.__name__ == "Advantage":
        return ["about"]
    if model is DisAdvantage or model.__name__ == "DisAdvantage":
        return ["about"]
    if model is RealExample or model.__name__ == "RealExample":
        return ["name", "about", "source_code"]
    return []  # на случай новых инлайнов

def _merge_original_with_formset(original_qs, formset, fields):
    """
    Возвращает финальный список словарей данных по инлайн-модели:
    берем все элементы оригинала и накладываем изменения из formset:
      - изменённые - заменяем значениями из формы
      - новые - добавляем
      - удалённые - исключаем
    """
    #  всё из оригинала
    by_pk = {}
    for inst in original_qs:
        data = model_to_dict(inst, fields=fields)
        data["_pk"] = inst.pk
        by_pk[inst.pk] = data

    # применяем изменения из формсета
    deleted = set(f.instance.pk for f in getattr(formset, "deleted_forms", []) if f.instance.pk)

    for f in formset.forms:
        if not f.is_valid():
            continue 
        cd = f.cleaned_data

        # явно помеченные на удаление через чекбокс DELETE
        if cd.get("DELETE"):
            if f.instance.pk:
                deleted.add(f.instance.pk)
            continue

        row = {k: cd.get(k) for k in fields}
        if f.instance.pk:
            # редактирование существующей строки
            by_pk[f.instance.pk] = {"_pk": f.instance.pk, **row}
        else:
            # новая строка (у формы нет pk)
            by_pk[f"__new__{id(f)}"] = {"_pk": None, **row}

    # исключаем удалённые
    for pk in list(by_pk.keys()):
        if isinstance(pk, int) and pk in deleted:
            del by_pk[pk]

    return list(by_pk.values())

class PatternAdmin(admin.ModelAdmin):
    fields = (
        "name",
        "category", 
        "tag",
        "similar_patterns",
        "catalog_img_link",
        "about_catalog_page",  
        "purpose",
        "links",
        "about_ad_dis",
    )

    raw_id_fields = ("category", "tag", "similar_patterns") 
    autocomplete_fields = ("category", "tag", "similar_patterns",) 

    search_fields = ("name",)
    list_display  = ("name", "category", "updated_by", "updated_at", "original_view",)

    exclude = ("commit_status", "is_commit", "commit_to_id", "commit_to", "updated_by", "updated_at",)

    list_filter = ("category",)

    inlines = [AdvantageInline, DisAdvantageInline,
            RealExampleInline,
    ]

    def original_view(self, obj):
        url = reverse("pattern_view", args=[obj.pk])
        return format_html('<a class="btn btn-primary btn-sm" target="_blank" href="{}">Просмотр на сайте</a>', url)
    original_view.short_description = "Просмотр"

    formfield_overrides = { 
        models.TextField: {'widget': TinyMCE(mce_attrs={'height': 560, 'width': 1300})}
    }

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        return qs.filter(is_commit=False)

    def get_object(self, request, object_id, from_field=None):

        queryset = self.model._default_manager.all()

        model = self.model
        if from_field is None:
            field = model._meta.pk
        else:
            field = model._meta.get_field(from_field)

        try:
            object_id = field.to_python(unquote(object_id))
        except (ValidationError, ValueError):
            return None

        try:
            return queryset.get(**{field.name: object_id})
        except model.DoesNotExist:
            return None


    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "commit_to":
            kwargs["queryset"] = Pattern.objects.filter(is_commit=False)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if request.user.is_authenticated and is_student(request.user) and not obj.is_commit:
            with transaction.atomic():
                # создаём пустой pattern-коммит
                commit = Pattern.objects.create(
                    is_commit=True,
                    commit_to=obj,
                    updated_by=request.user,
                    commit_status=CommitStatus.objects.get(code=WAIT),

                    # простые поля берём из obj (они уже из формы)
                    name=obj.name,
                    category=obj.category,
                    catalog_img_link=obj.catalog_img_link,
                    about_catalog_page=obj.about_catalog_page,
                    purpose=obj.purpose,
                    links=obj.links,
                    about_ad_dis=obj.about_ad_dis,
                )

                # Передадим коммит на следующий этап
                request._commit_for_inline = commit
                return 
        else:
            obj.updated_by = request.user
            super().save_model(request, obj, form, change)

    def save_related(self, request, form, formsets, change):
        """
        Сюда приходят m2m и инлайны. Если студент — пишем их в commit,
        а не в оригинал. Оригинал не трогаем.
        """
        commit = getattr(request, "_commit_for_inline", None)
        if commit and is_student(request.user):

            tags = form.cleaned_data.get("tag")
            similars = form.cleaned_data.get("similar_patterns")

            if tags is not None:
                commit.tag.set(tags)

            if similars is not None:
                commit.similar_patterns.set(
                    similars.filter(is_commit=False)
                )

            # --- Инлайны: копируем все из оригинала ---
            original = commit.commit_to

            # Обрабатываем каждый инлайн-formset отдельно
            for formset in formsets:
                model = formset.model
                fields = _fields_for_inline_model(model)
                if not fields:
                    # если появятся другие инлайны — просто пропустим их
                    continue

                # QS оригинала по текущей инлайн-модели
                orig_qs = model.objects.filter(pattern=original).only(*fields).order_by("id")

                # Смешиваем оригинал + изменения из формы
                rows = _merge_original_with_formset(orig_qs, formset, fields)

                # Создаём строки, привязанные к коммиту
                objs = []
                for row in rows:
                    payload = {k: row[k] for k in fields}
                    # Пропускаем пустые строки
                    if not any(payload.values()):
                        continue

                    objs.append(model(pattern=commit, **payload))
                    
                model.objects.bulk_create(objs)

                # Чистим атрибуты, чтобы админка не падала на construct_change_message
                formset.new_objects = []
                formset.changed_objects = []
                formset.deleted_objects = []

            return

        return super().save_related(request, form, formsets, change)
        

    def has_module_permission(self, request):
        if is_student(request.user):
            return False
        return super().has_module_permission(request)

    def has_view_permission(self, request, obj=None):
        if is_student(request.user) and not is_commit_owner(request, obj):
            return False
        return super().has_view_permission(request, obj)
    

    def has_add_permission(self, request):
        if is_student(request.user):
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        if is_student(request.user) and not is_commit_owner(request, obj):
            return False
        return super().has_delete_permission(request, obj)

    class Meta:
        verbose_name = "Паттерн"
        verbose_name_plural = "Паттерны"
