from rest_framework import serializers

from .models import Contact, ContactLabel, ContactNote, Label


class LabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Label
        fields = ("id", "title", "description", "color", "created_at")
        read_only_fields = ("id", "created_at")


class ContactNoteSerializer(serializers.ModelSerializer):
    user_display = serializers.CharField(source="user.__str__", read_only=True)

    class Meta:
        model = ContactNote
        fields = ("id", "contact", "user", "user_display", "content", "created_at")
        read_only_fields = ("id", "user", "created_at")


class ContactLabelSerializer(serializers.ModelSerializer):
    label_title = serializers.CharField(source="label.title", read_only=True)

    class Meta:
        model = ContactLabel
        fields = ("id", "contact", "label", "label_title", "created_at")
        read_only_fields = ("id", "created_at")


class ContactSerializer(serializers.ModelSerializer):
    labels = LabelSerializer(source="contact_labels.label", many=True, read_only=True)

    class Meta:
        model = Contact
        fields = (
            "id", "name", "email", "phone", "avatar", "identifier",
            "custom_attributes", "city", "country",
            "last_activity_at", "created_at", "updated_at", "labels",
        )
        read_only_fields = ("id", "last_activity_at", "created_at", "updated_at")


class ContactListSerializer(serializers.ModelSerializer):
    """Lighter serializer for list views."""

    class Meta:
        model = Contact
        fields = (
            "id", "name", "email", "phone", "city", "country",
            "last_activity_at", "created_at",
        )
