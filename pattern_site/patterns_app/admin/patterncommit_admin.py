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
Pattern, PatternCommit, Tag, Advantage, DisAdvantage, RealExample

from .inlines_admin import RealExampleInline, AdvantageInline, DisAdvantageInline

from ..helpers import is_student, is_teacher, is_commit_owner


from ..admin_views import CommitCompareView
class PatternCommitAdmin(admin.ModelAdmin):
    autocomplete_fields = ("category", "tag", "similar_patterns")
    raw_id_fields = ("category", "tag", "similar_patterns")

    formfield_overrides = {
        models.TextField: {'widget': TinyMCE()}
    }
    
    list_display = ("original_name", "original_category", "commit_id", "updated_by_view", "updated_at_view", "commit_status_view", "view_changes", "edit_commit")
    list_display_links = None
    search_fields = ("commit_to__name", "commit_to__category__name")
    list_filter = ("commit_to__category",)
    list_select_related = ("commit_to", "commit_to__category")

    def get_queryset(self, request):
        qs = super().get_queryset(request).filter(is_commit=True).select_related("commit_to", "commit_to__category")

        if request.user.is_authenticated and is_student(request.user) and not is_teacher(request.user):
            qs = qs.filter(updated_by=request.user)

        return qs

    def original_name(self, obj):
        return obj.commit_to.name
    original_name.short_description = "Оригинальное имя"

    def original_category(self, obj):
        return obj.commit_to.category
    original_category.short_description = "Категория"

    def commit_id(self, obj):
        return obj.id
    commit_id.short_description = "ID коммита"

    def updated_by_view(self, obj):
        return obj.updated_by
    updated_by_view.short_description = "Кто изменил"

    def updated_at_view(self, obj):
        return obj.updated_at
    updated_at_view.short_description = "Дата изменения"

    def view_changes(self, obj):
        if obj.commit_status.code == "wait":
            url = reverse("admin:patterns_app_patterncommit_changes", args=[obj.pk])
            return format_html('<a class="btn btn-primary btn-sm" href="{}">Просмотр изменений</a>', url)
        else:
            return ""
    view_changes.short_description = ""

    def commit_status_view(self, obj):
        if obj.commit_status.code == "decline":
            return "❌" + obj.commit_status.name
        if obj.commit_status.code == "approve":
            return "✅" + obj.commit_status.name
        if obj.commit_status.code == "wait":
            return "⏳" + obj.commit_status.name
    commit_status_view.short_description = "Статус"

    def edit_commit(self, obj):
        if obj.commit_status.code == "wait":
            url = reverse("admin:patterns_app_pattern_change", args=[obj.id])
            return format_html('<a class="btn btn-primary btn-sm" href="{}">Изменить</a>', url)
        else:
            return ""
    edit_commit.short_description = ""

    def get_urls(self):
        return [
            path(
                "<int:pk>/",
                self.admin_site.admin_view(CommitCompareView.as_view()),
                name="patterns_app_patterncommit_changes",
            ),
            *super().get_urls(),
        ]
