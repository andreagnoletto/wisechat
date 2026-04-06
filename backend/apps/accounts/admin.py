from django.contrib import admin

from .models import Account, AccountMembership


class AccountMembershipInline(admin.TabularInline):
    model = AccountMembership
    extra = 1


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ("name", "domain", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "domain")
    inlines = [AccountMembershipInline]
