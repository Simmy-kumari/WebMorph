"""DRF serializers for WebMorph (AdaptUI) API."""
from rest_framework import serializers

from .models import AdaptationHistory, Feedback, UserPreference


class AdaptRequestSerializer(serializers.Serializer):
    prompt = serializers.CharField(min_length=1, max_length=500, trim_whitespace=True)
    signals = serializers.DictField(required=False, default=dict)
    force_demo = serializers.BooleanField(required=False, default=False)


class FeedbackCreateSerializer(serializers.Serializer):
    history_id = serializers.IntegerField()
    rating = serializers.ChoiceField(choices=['helpful', 'not_helpful'])
    comment = serializers.CharField(required=False, allow_blank=True, default='', max_length=500)


class AdaptationHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = AdaptationHistory
        fields = ('id', 'prompt', 'intent', 'plan_json', 'variant', 'source', 'duration_ms', 'created_at')


class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = ('font_size', 'high_contrast', 'simplified', 'reduced_motion', 'large_buttons', 'updated_at')
        read_only_fields = ('updated_at',)
