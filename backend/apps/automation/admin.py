from django.contrib import admin

from .models import AutomationAction, AutomationCondition, AutomationRule


class ConditionInline(admin.TabularInline):
    model = AutomationCondition
    extra = 1


class ActionInline(admin.TabularInline):
    model = AutomationAction
    extra = 1


@admin.register(AutomationRule)
class AutomationRuleAdmin(admin.ModelAdmin):
    list_display = ("name", "event_type", "is_active", "priority", "created_at")
    list_filter = ("event_type", "is_active")
    search_fields = ("name",)
    inlines = [ConditionInline, ActionInline]
