from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout
from django.views.decorators.http import require_POST
from django.template.loader import select_template
from django.http import HttpResponse
from .models import Tag, Category, Pattern, Advantage, DisAdvantage, RealExample
from django.contrib import messages
from django.db.models import Q

def logout_view(request):
    logout(request)
    messages.warning(request, "Выход из аккаунта выполнен")
    return redirect('patterns_list')

def patterns_list(request):
    model = Pattern

    qs = (
        model.objects
        .filter(is_commit=False)
        .select_related('category')
        .prefetch_related('tag')
        .order_by('name')
    )

    category_id = request.GET.get('category', '')
    tag_ids = request.GET.getlist('tags', '')
    q = (request.GET.get('q') or '').strip()

    if q:
        qs = qs.filter(
            Q(name__icontains=q) |
            Q(purpose__icontains=q) |
            Q(about_catalog_page__icontains=q) |
            Q(about_ad_dis__icontains=q) |
            Q(category__name__icontains=q) |
            Q(tag__name__icontains=q)
        )

    if category_id:
        qs = qs.filter(category_id=category_id)
    for tag_id in tag_ids:
        qs = qs.filter(tag__id=tag_id)

    qs = qs.distinct()

    context = {
        "patterns": qs,
        "categories": Category.objects.order_by("name"),
        "tags": Tag.objects.order_by("name"),
        "category_id": category_id,
        "tag_ids": tag_ids,
        "q": q,
        "total": qs.count(),
    }

    return render(request, "patterns_list.html", context=context)

def pattern_view(request, pk):
    model = Pattern
    pattern = get_object_or_404(model, pk=pk, is_commit=False)

    similar_patterns = pattern.similar_patterns.filter(is_commit=False).order_by('name')
    tags_qs = pattern.tag.order_by('name')

    advantages = Advantage.objects.filter(pattern=pattern)
    disadvantages = DisAdvantage.objects.filter(pattern=pattern)
    real_examples = RealExample.objects.filter(pattern=pattern)

    context = {
        "pattern": pattern,
        "similar_patterns": similar_patterns,
        "tags_qs": tags_qs,
        "advantages": advantages,
        "disadvantages": disadvantages,
        "real_examples": real_examples,
    }
    
    return render(request, "pattern_view/pattern_view.html", context=context)

