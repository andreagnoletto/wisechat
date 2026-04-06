from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Team, TeamMember, User


class TeamMemberInline(admin.TabularInline):
    model = TeamMember
    extra = 1


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "display_name", "availability", "is_staff")
    list_filter = ("availability", "is_staff", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Agent Info", {"fields": ("display_name", "phone", "avatar", "availability")}),
    )


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    inlines = [TeamMemberInline]
