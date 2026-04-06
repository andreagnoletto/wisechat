from rest_framework import serializers

from .models import Team, TeamMember, User


class UserSerializer(serializers.ModelSerializer):
    account_id = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id", "username", "email", "first_name", "last_name",
            "display_name", "phone", "avatar", "availability",
            "is_active", "is_staff", "date_joined", "account_id", "role",
        )
        read_only_fields = ("id", "date_joined", "account_id", "role")

    def get_account_id(self, obj):
        membership = obj.account_memberships.first()
        return membership.account_id if membership else None

    def get_role(self, obj):
        membership = obj.account_memberships.first()
        return membership.role if membership else None


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "id", "username", "email", "password", "first_name",
            "last_name", "display_name", "phone",
        )
        read_only_fields = ("id",)

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class TeamMemberSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = TeamMember
        fields = ("id", "team", "user", "joined_at")
        read_only_fields = ("id", "joined_at")


class TeamSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(source="team_members.count", read_only=True)

    class Meta:
        model = Team
        fields = ("id", "name", "description", "is_active", "member_count", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")
