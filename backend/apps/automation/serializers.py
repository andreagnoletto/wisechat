from rest_framework import serializers

from .models import AutomationAction, AutomationCondition, AutomationRule


class AutomationConditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AutomationCondition
        exclude = ("rule",)


class AutomationActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AutomationAction
        exclude = ("rule",)


class AutomationRuleSerializer(serializers.ModelSerializer):
    conditions = AutomationConditionSerializer(many=True)
    actions = AutomationActionSerializer(many=True)

    class Meta:
        model = AutomationRule
        fields = (
            "id",
            "name",
            "description",
            "event_type",
            "is_active",
            "priority",
            "conditions",
            "actions",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("created_at", "updated_at")

    def create(self, validated_data):
        conditions_data = validated_data.pop("conditions", [])
        actions_data = validated_data.pop("actions", [])
        validated_data["created_by"] = self.context["request"].user

        rule = AutomationRule.objects.create(**validated_data)

        for cond in conditions_data:
            AutomationCondition.objects.create(rule=rule, **cond)
        for act in actions_data:
            AutomationAction.objects.create(rule=rule, **act)

        return rule

    def update(self, instance, validated_data):
        conditions_data = validated_data.pop("conditions", None)
        actions_data = validated_data.pop("actions", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if conditions_data is not None:
            instance.conditions.all().delete()
            for cond in conditions_data:
                AutomationCondition.objects.create(rule=instance, **cond)

        if actions_data is not None:
            instance.actions.all().delete()
            for act in actions_data:
                AutomationAction.objects.create(rule=instance, **act)

        return instance


class AutomationRuleListSerializer(serializers.ModelSerializer):
    conditions_count = serializers.IntegerField(source="conditions.count", read_only=True)
    actions_count = serializers.IntegerField(source="actions.count", read_only=True)

    class Meta:
        model = AutomationRule
        fields = (
            "id",
            "name",
            "event_type",
            "is_active",
            "priority",
            "conditions_count",
            "actions_count",
            "created_at",
        )
