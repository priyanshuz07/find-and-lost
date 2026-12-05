from django.contrib import admin

from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "location", "item_date", "owner", "is_resolved")
    list_filter = ("kind", "is_resolved")
    search_fields = ("title", "location", "description", "owner__username")
