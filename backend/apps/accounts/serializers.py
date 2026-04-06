from rest_framework import serializers

from .models import Account, AccountMembership


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ("id", "name", "domain", "locale", "is_active", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class AccountMembershipSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = AccountMembership
        fields = ("id", "account", "user", "username", "role", "created_at")
        read_only_fields = ("id", "created_at")
