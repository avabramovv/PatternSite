from django.contrib import admin, messages
from django.shortcuts import get_object_or_404, render, redirect
from django.views import View
from django.forms import modelform_factory
from django.db import models

from tinymce.widgets import TinyMCE

from .models import PatternCommit, Pattern, Advantage, DisAdvantage, RealExample, CommitStatus
from .helpers import is_student

from django import forms
from django.db import transaction

APPROVE = "approve"
DECLINE = "decline"
APPROVE_POST = "approve"
REJECT_POST = "reject"

# ----------------------------------------
class ReadonlyFormMixin:
    """Отключает все поля формы (readonly в UI)."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.disabled = True

class RealExampleDisplayForm(ReadonlyFormMixin, forms.ModelForm):
    """Форма для показа RealExample c TinyMCE, read-only."""
    class Meta:
        model  = RealExample
        fields = ["name", "about", "source_code"]
        widgets = {
            "about": TinyMCE(),
            "source_code": TinyMCE(),
        }

def build_realexample_forms(qs, prefix_base):
    """Собирает список форм RealExample + суммарный media для TinyMCE."""
    forms = []
    media = None
    for inst in qs:
        frm = RealExampleDisplayForm(instance=inst, prefix=f"{prefix_base}-{inst.pk}")
        forms.append(frm)
        media = frm.media if media is None else (media + frm.media)
    return forms, (media or forms[0].media if forms else None)
# ----------------------------------------

def _get_forms(request, ma, arr, fields=None):
    forms = []
    for el in arr:
        forms.append(ma.get_form(request, obj=el, fields=fields))

    return forms

def _get_form_view(model, request, obj, fields, instance, prefix):
    ma = admin.site._registry[model]
    Form = ma.get_form(request, obj=obj, fields=fields)
    return Form(instance=instance, prefix=prefix)
    

def load_inlines(model, pattern, only_fields):
    return model.objects.filter(pattern=pattern).only(*only_fields).order_by("id")

class CommitCompareView(View):
    template_name = "admin/compare_commits.html"
    fields = [
        "name", "category", "tag", 
        "similar_patterns", "catalog_img_link", "about_catalog_page",
        "purpose",
        "links",
        "about_ad_dis",
    ]
    
    def get(self, request, pk: int):
        commit_obj = get_object_or_404(PatternCommit, pk=pk)
        original = commit_obj.commit_to

        form_orig = _get_form_view(Pattern, request, original, self.fields, original, "orig")
        form_commit = _get_form_view(PatternCommit, request, commit_obj, self.fields, commit_obj, "commit")


        # инлайны
        orig_adv = load_inlines(Advantage, original, ["about"])
        orig_dis = load_inlines(DisAdvantage, original, ["about"])


        commit_adv = load_inlines(Advantage, commit_obj, ["about"])
        commit_dis = load_inlines(DisAdvantage, commit_obj, ["about"])


        orig_real_qs = load_inlines(RealExample, original,   ["name", "about", "source_code"])
        commit_real_qs = load_inlines(RealExample, commit_obj, ["name", "about", "source_code"])

        orig_real_forms, orig_real_media = build_realexample_forms(orig_real_qs,   "orig-real")
        commit_real_forms, commit_real_media = build_realexample_forms(commit_real_qs, "commit-real")

        # общий media: формы главные + все RealExample-формы
        media = form_orig.media + form_commit.media
        if orig_real_media:
            media += orig_real_media
        if commit_real_media:
            media += commit_real_media

        context = {
            **admin.site.each_context(request),
            "opts": PatternCommit._meta,

            "obj1": original,
            "obj2": commit_obj,

            "form_orig": form_orig,
            "form_commit": form_commit,

            "orig_adv": orig_adv,
            "orig_dis": orig_dis,
            "commit_adv": commit_adv,
            "commit_dis": commit_dis,
            "orig_real_forms": orig_real_forms,
            "commit_real_forms": commit_real_forms,

            "title": f"Сравнение паттернов (коммит #{commit_obj.pk})",
            "media": media,
            "is_student": is_student(request.user)
        }
        
        return render(request, self.template_name, context)

    def post(self, request, pk: int):
        commit_obj = get_object_or_404(PatternCommit, pk=pk)
        original = commit_obj.commit_to

        if APPROVE_POST in request.POST and not is_student(request.user):
            with transaction.atomic():
                new_values = {
                    "name": commit_obj.name,
                    "category_id": commit_obj.category_id,
                    "catalog_img_link": commit_obj.catalog_img_link,
                    "about_catalog_page": commit_obj.about_catalog_page,
                    "purpose": commit_obj.purpose,
                    "about_ad_dis": commit_obj.about_ad_dis,
                    "links": commit_obj.links,
                    "updated_by": commit_obj.updated_by,
                }
                tag_ids = list(commit_obj.tag.values_list("id", flat=True))
                similar_ids = list(commit_obj.similar_patterns.values_list("id", flat=True))


                # commit_obj.delete()
                commit_obj.commit_status = CommitStatus.objects.get(code=APPROVE)
                commit_obj.save()

                for field, value in new_values.items():
                    setattr(original, field, value)
                original.save()

                # Проставляем M2M
                original.tag.set(tag_ids)
                original.similar_patterns.set(similar_ids)

                #  Инлайны 
                Advantage.objects.filter(pattern=original).delete()
                DisAdvantage.objects.filter(pattern=original).delete()
                RealExample.objects.filter(pattern=original).delete()

                Advantage.objects.bulk_create([
                    Advantage(pattern=original, about=a.about)
                    for a in Advantage.objects.filter(pattern=commit_obj)
                ])
                DisAdvantage.objects.bulk_create([
                    DisAdvantage(pattern=original, about=d.about)
                    for d in DisAdvantage.objects.filter(pattern=commit_obj)
                ])
                RealExample.objects.bulk_create([
                    RealExample(
                        pattern=original,
                        name=r.name,
                        about=r.about,
                        source_code=r.source_code,
                    )
                    for r in RealExample.objects.filter(pattern=commit_obj)
                ])

            messages.success(request, f"Коммит #{pk} одобрен и применён.")
            return redirect("admin:patterns_app_pattern_changelist")

        if REJECT_POST in request.POST and not is_student(request.user):
            # commit_obj.delete()
            commit_obj.commit_status = CommitStatus.objects.get(code=DECLINE)
            commit_obj.save()
            messages.warning(request, f"Коммит #{pk} отклонён")
            return redirect("admin:patterns_app_patterncommit_changelist")

        return redirect("admin:patterns_app_patterncommit_changelist")
