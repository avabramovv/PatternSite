from django import template
import re

register = template.Library()

ALIASES = {
    "py": "python", "python3": "python",
    "js": "javascript", "node": "javascript", "nodejs": "javascript",
    "javascript1.8": "javascript", "mjs": "javascript", "cjs": "javascript",
    "ts": "typescript",
    "cxx": "cpp", "cplusplus": "cpp", "c++": "cpp", "cpp": "cpp",
    "cs": "csharp", "c#": "csharp",
    "sh": "bash", "zsh": "bash", "ksh": "bash",
    "ps": "powershell", "ps1": "powershell",
    "markup": "html", "xhtml": "html", "xml": "html",
    "scss": "css", "sass": "css", "less": "css",
    "golang": "go", "objc": "objectivec", "objective-c": "objectivec",
}

LANGUAGE_BADGE = {
    "python":      "badge-success",
    "java":        "badge-error",
    "javascript":  "badge-warning",
    "typescript":  "badge-primary",
    "c":           "badge-neutral",
    "cpp":         "badge-info",
    "csharp":      "badge-accent",
    "go":          "badge-info",
    "rust":        "badge-neutral",
    "php":         "badge-secondary",
    "ruby":        "badge-rose-500",  
    "kotlin":      "badge-secondary",
    "swift":       "badge-warning",
    "scala":       "badge-error",
    "sql":         "badge-secondary",
    "html":        "badge-warning",
    "css":         "badge-info",
    "bash":        "badge-neutral",
    "powershell":  "badge-secondary",
    "r":           "badge-info",
    "matlab":      "badge-warning",
    "dart":        "badge-primary",
    "lua":         "badge-accent",
    "objectivec":  "badge-neutral",
}

DISPLAY_NAME = {
    "cpp": "C++",
    "csharp": "C#",
    "sql": "SQL",
    "html": "HTML",
    "css": "CSS",
    "go": "Go",
    "r": "R",
    "objectivec": "Objective-C",
}

LANG_PATTERN = re.compile(
    r'\blanguage-([A-Za-z0-9_+\-#\.]+)\b'
)

def _canon(lang_raw: str) -> str:
    key = lang_raw.strip().lower()
    return ALIASES.get(key, key)

@register.filter
def extract_language_class(html: str) -> str:
    if not html:
        return "text"
    m = LANG_PATTERN.search(html)
    if not m:
        return "text"
    return _canon(m.group(1))

@register.filter
def language_badge_class(lang: str) -> str:
    if not lang:
        return "badge-outline"
    lang = _canon(lang)
    return LANGUAGE_BADGE.get(lang, "badge-outline")

@register.filter
def language_display(lang: str) -> str:
    if not lang:
        return "Text"
    lang = _canon(lang)
    return DISPLAY_NAME.get(lang, lang.capitalize())



import hashlib
import re


CATEGORY_COLOR_OVERRIDES = {
    "порождающие": "badge-primary",
    "структурные": "badge-info",
    "поведенческие": "badge-success",
    "инкапсуляция": "badge-secondary",
    "наследование": "badge-accent",
    "управление зависимостями": "badge-warning",
    "контроль экземпляра": "badge-success",
    "доступ к ресурсу": "badge-info",
    "глобальное состояние": "badge-error",
    "событийная модель": "badge-primary",
    "производительность": "badge-secondary",
    "архитектура": "badge-neutral",
    "оптимизация": "badge-accent",
}


CATEGORY_COLOR_PALETTE = [
    "badge-primary",
    "badge-secondary",
    "badge-accent",
    "badge-info",
    "badge-success",
    "badge-warning",
    "badge-error",
    "badge-neutral",
]

def _norm_cat(s: str) -> str:
    if not s:
        return ""
    # приводим к стабильному ключу
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s

@register.filter
def category_badge_class(name: str) -> str:
    """
    Возвращает класс бейджа DaisyUI для категории:
    - если категория в overrides — берём его,
    - иначе стабильно хешируем имя в одну из палитры.
    """
    key = _norm_cat(name)
    if not key:
        return "badge-outline"  # 'Без категории' / None

    if key in CATEGORY_COLOR_OVERRIDES:
        return CATEGORY_COLOR_OVERRIDES[key]

    h = int(hashlib.md5(key.encode("utf-8")).hexdigest(), 16)
    return CATEGORY_COLOR_PALETTE[h % len(CATEGORY_COLOR_PALETTE)]