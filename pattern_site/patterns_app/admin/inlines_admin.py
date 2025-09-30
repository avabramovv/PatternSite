from django.contrib import admin, messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import path, reverse
from django.utils.html import format_html
from django.views import View
from django.forms import Textarea
from django import forms
from django.db import models, transaction
from django.contrib.admin.utils import unquote
from django.core.exceptions import ValidationError

from tinymce.widgets import TinyMCE
from django.utils.translation import gettext_lazy as _

from ..models import Category,\
Pattern, PatternCommit, Tag, Advantage, DisAdvantage, RealExample

from ..helpers import is_student, is_teacher, is_commit_owner

COMMON_PLUGINS = "advlist lists link charmap code codesample"
COMMON_TOOLBAR = (
    "undo redo | blocks | "
    "bold italic backcolor | alignleft aligncenter "
    "alignright alignjustify | bullist numlist outdent indent | "
    "removeformat | codesample | code | help"
)

class RealExampleAdmin(admin.ModelAdmin):
    def get_model_perms(self, request):
        if is_student(request.user) or is_teacher(request.user):
            return {}
        return super().get_model_perms(request)


class RealExampleInline(admin.TabularInline): 
    model = RealExample
    extra = 0

    formfield_overrides = {
        models.TextField: {'widget': TinyMCE(

            attrs={
                'class': 'tinymce-inline',
                'data-tiny-size': 'default',
                'data-tiny-plugins': COMMON_PLUGINS,
                'data-tiny-toolbar': COMMON_TOOLBAR,
            },

            mce_attrs={
                'branding': False,
                'plugins': COMMON_PLUGINS,
                'toolbar': COMMON_TOOLBAR,
            }
        )}
    }

    class Media:
        js = (
            'admin/js/jquery.init.js',
            'update_tinymce_inline.js',
        )

class AdvantageAdmin(admin.ModelAdmin):
    def get_model_perms(self, request):
        if is_student(request.user) or is_teacher(request.user):
            return {}
        return super().get_model_perms(request)

class AdvantageInline(admin.TabularInline):
    model = Advantage
    extra = 0
    fields = ("about",)

    formfield_overrides = {
        models.TextField: {'widget': TinyMCE(
            attrs={
                'class': 'tinymce-inline',
                'data-tiny-size': 'wide',
                'data-tiny-plugins': COMMON_PLUGINS,
                'data-tiny-toolbar': COMMON_TOOLBAR,
            },

            mce_attrs={
                'menubar': False, 'branding': False,
                'height': 260, 'width': 1100,
                'plugins': COMMON_PLUGINS,
                'toolbar': COMMON_TOOLBAR,
            }
        )}
    }

    class Meta:
        verbose_name = _("Преимущество")
        verbose_name_plural = _("Преимущества")
    
    class Media:
        js = (
            'admin/js/jquery.init.js',
            'update_tinymce_inline.js',
        )

class DisAdvantageAdmin(admin.ModelAdmin):
    def get_model_perms(self, request):
        if is_student(request.user) or is_teacher(request.user):
            return {}
        return super().get_model_perms(request)

class DisAdvantageInline(admin.TabularInline):
    model = DisAdvantage
    extra = 0
    fields = ("about",)

    formfield_overrides = {
        models.TextField: {'widget': TinyMCE(
            attrs={
                'class': 'tinymce-inline',
                'data-tiny-size': 'wide',
                'data-tiny-plugins': COMMON_PLUGINS,
                'data-tiny-toolbar': COMMON_TOOLBAR,
            },

            mce_attrs={
                'menubar': False, 'branding': False,
                'height': 260, 'width': 1100,
                'plugins': COMMON_PLUGINS,
                'toolbar': COMMON_TOOLBAR,
            }
        )}
    }
    
    class Meta:
        verbose_name = _("Недостаток")
        verbose_name_plural = _("Недостаток")
    
    class Media:
        js = (
            'admin/js/jquery.init.js',
            'update_tinymce_inline.js',
        )