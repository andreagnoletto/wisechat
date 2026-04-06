import django_filters

from .models import Conversation


class ConversationFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=Conversation.Status.choices)
    priority = django_filters.ChoiceFilter(choices=Conversation.Priority.choices)
    assignee = django_filters.NumberFilter(field_name="assignee_id")
    team = django_filters.NumberFilter(field_name="team_id")
    contact = django_filters.NumberFilter(field_name="contact_id")
    channel_type = django_filters.CharFilter()

    class Meta:
        model = Conversation
        fields = ["status", "priority", "assignee", "team", "contact", "channel_type"]
