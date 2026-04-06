from django.contrib import admin

from .models import Contact, ContactLabel, ContactNote, Label


class ContactNoteInline(admin.TabularInline):
    model = ContactNote
    extra = 0
    readonly_fields = ("created_at",)


class ContactLabelInline(admin.TabularInline):
    model = ContactLabel
    extra = 1


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "city", "country", "last_activity_at")
    list_filter = ("country",)
    search_fields = ("name", "email", "phone", "identifier")
    inlines = [ContactNoteInline, ContactLabelInline]


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ("title", "color", "created_at")
    search_fields = ("title",)
