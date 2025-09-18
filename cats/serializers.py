from rest_framework import serializers
from .models import SpyCat, Mission, Target
from .services.catapi import is_valid_breed

# --- CATS ---
class SpyCatSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpyCat
        fields = ["id", "name", "years_of_experience", "breed", "salary"]

    def validate_breed(self, value):
        if not is_valid_breed(value):
            raise serializers.ValidationError("Unknown cat breed (validated via TheCatAPI).")
        return value


class SpyCatSalarySerializer(serializers.ModelSerializer):
    class Meta:
        model = SpyCat
        fields = ["salary"]


# --- MISSIONS and TARGETS ---
class TargetCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    country = serializers.CharField(max_length=80)
    notes = serializers.CharField(required=False, allow_blank=True, default="")
    is_completed = serializers.BooleanField(required=False, default=False)


class TargetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Target
        fields = ["id", "name", "country", "notes", "is_completed"]


class MissionCreateSerializer(serializers.Serializer):
    targets = TargetCreateSerializer(many=True)

    def validate_targets(self, targets):
        if not (1 <= len(targets) <= 3):
            raise serializers.ValidationError("Mission must have between 1 and 3 targets.")
        return targets

    def create(self, validated_data):
        targets_data = validated_data.pop("targets")
        mission = Mission.objects.create()
        Target.objects.bulk_create([Target(mission=mission, **t) for t in targets_data])
        return mission


class MissionSerializer(serializers.ModelSerializer):
    targets = TargetSerializer(many=True, read_only=True)
    assigned_cat_id = serializers.IntegerField(source="assigned_cat.id", read_only=True)

    class Meta:
        model = Mission
        fields = ["id", "is_completed", "assigned_cat_id", "targets", "created_at"]


class TargetUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Target
        fields = ["notes", "is_completed"]

    def validate(self, attrs):
        target = self.instance
        mission = target.mission

        # frizz updaters
        if mission.is_completed or target.is_completed:
            # prohibit changing notes or removing completed
            if "notes" in attrs or ("is_completed" in attrs and attrs["is_completed"] is False):
                raise serializers.ValidationError("Target or mission completed — updates are frozen.")
        return attrs

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        # auto-completion of the mission if all objectives are completed
        mission = instance.mission
        if not mission.is_completed:
            if not mission.targets.filter(is_completed=False).exists():
                mission.is_completed = True
                mission.save(update_fields=["is_completed"])
        return instance
