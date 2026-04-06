from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import AccountMembership
from apps.accounts.permissions import IsAdminUser

from .models import Team, TeamMember, User
from .serializers import TeamMemberSerializer, TeamSerializer, UserCreateSerializer, UserSerializer


def _resolve_account(request):
    """Resolve account from X-Account-Id header or first membership."""
    if hasattr(request, "account") and request.account:
        return request.account
    if not hasattr(request, "user") or not request.user.is_authenticated:
        return None
    account_id = request.headers.get("X-Account-Id")
    if account_id:
        m = AccountMembership.objects.filter(
            user=request.user, account_id=account_id, account__is_active=True,
        ).select_related("account").first()
    else:
        m = AccountMembership.objects.filter(
            user=request.user, account__is_active=True,
        ).select_related("account").first()
    if m:
        request.account = m.account
        return m.account
    return None


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated]
    search_fields = ["username", "email", "first_name", "last_name", "display_name"]
    ordering_fields = ["username", "date_joined"]
    filterset_fields = ["availability", "is_active"]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsAdminUser()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        account = _resolve_account(self.request)
        if account:
            user_ids = AccountMembership.objects.filter(
                account=account,
            ).values_list("user_id", flat=True)
            return qs.filter(id__in=user_ids)
        return qs.none()

    def perform_create(self, serializer):
        user = serializer.save()
        account = _resolve_account(self.request)
        if account:
            role = self.request.data.get("role", "agent")
            if role not in ("administrator", "agent"):
                role = "agent"
            AccountMembership.objects.get_or_create(
                account=account, user=user,
                defaults={"role": role},
            )
        return user

    @action(detail=False, methods=["get"])
    def me(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @action(detail=True, methods=["patch"])
    def availability(self, request, pk=None):
        user = self.get_object()
        new_availability = request.data.get("availability")
        if new_availability not in dict(User.Availability.choices):
            return Response(
                {"detail": "Invalid availability value."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.availability = new_availability
        user.save(update_fields=["availability"])
        return Response(UserSerializer(user).data)


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name"]
    filterset_fields = ["is_active"]

    def get_queryset(self):
        qs = super().get_queryset()
        if hasattr(self.request, "account") and self.request.account:
            return qs.filter(account=self.request.account)
        return qs.none()

    def perform_create(self, serializer):
        if hasattr(self.request, "account") and self.request.account:
            serializer.save(account=self.request.account)
        else:
            serializer.save()

    @action(detail=True, methods=["get"])
    def members(self, request, pk=None):
        team = self.get_object()
        members = TeamMember.objects.filter(team=team).select_related("user")
        serializer = TeamMemberSerializer(members, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="add-member")
    def add_member(self, request, pk=None):
        team = self.get_object()
        user_id = request.data.get("user_id")
        if not user_id:
            return Response(
                {"detail": "user_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        membership, created = TeamMember.objects.get_or_create(team=team, user=user)
        if not created:
            return Response(
                {"detail": "User is already a member."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(
            TeamMemberSerializer(membership).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="remove-member")
    def remove_member(self, request, pk=None):
        team = self.get_object()
        user_id = request.data.get("user_id")
        deleted, _ = TeamMember.objects.filter(team=team, user_id=user_id).delete()
        if not deleted:
            return Response(
                {"detail": "Membership not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class RegisterView(viewsets.GenericViewSet):
    """
    Self-registration endpoint.
    Creates a new user along with a default Account and owner membership.
    """

    serializer_class = UserCreateSerializer
    permission_classes = [AllowAny]

    def create(self, request):
        from apps.accounts.models import Account, AccountMembership

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Create a default account for the new user
        account_name = request.data.get("account_name", f"{user.display_name or user.username}'s Account")
        account = Account.objects.create(name=account_name)
        AccountMembership.objects.create(
            account=account,
            user=user,
            role="administrator",
        )

        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )
