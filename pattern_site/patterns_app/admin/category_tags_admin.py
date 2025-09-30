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

from ..helpers import is_student, is_teacher, is_commit_owner

class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name__icontains",)

class TagAdmin(admin.ModelAdmin):
    search_fields = ("name__icontains",) 