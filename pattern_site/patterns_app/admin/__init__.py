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

from .category_tags_admin import CategoryAdmin, TagAdmin
from .customuser_admin import CustomUserAdmin
from .inlines_admin import RealExampleInline, AdvantageInline, DisAdvantageInline,\
 RealExampleAdmin, AdvantageAdmin, DisAdvantageAdmin
from .pattern_admin import PatternAdmin
from .patterncommit_admin import PatternCommitAdmin

admin.site.register(CommitStatus)

admin.site.register(Advantage, AdvantageAdmin)
admin.site.register(DisAdvantage, DisAdvantageAdmin)
admin.site.register(RealExample, RealExampleAdmin)

admin.site.register(Category, CategoryAdmin)
admin.site.register(Tag, TagAdmin)
admin.site.register(Pattern, PatternAdmin)
admin.site.register(PatternCommit, PatternCommitAdmin)

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
