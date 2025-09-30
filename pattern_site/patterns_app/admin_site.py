from django.contrib.admin import AdminSite

class MyAdminSite(AdminSite):
    def each_context(self, request):
        ctx = super().each_context(request)
        ctx["is_student"] = (
            request.user.is_authenticated
            and request.user.groups.filter(name="Students").exists()
        )
        return ctx