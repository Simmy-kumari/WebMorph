"""Database models for WebMorph (AdaptUI) scoped by guest_id."""
from django.db import models


class AdaptationHistory(models.Model):
    guest_id = models.CharField(max_length=128, db_index=True)
    prompt = models.TextField()
    intent = models.CharField(max_length=64, db_index=True)
    plan_json = models.JSONField(default=dict)
    variant = models.CharField(max_length=4, default='A')
    source = models.CharField(max_length=16, default='demo')
    duration_ms = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.guest_id}: {self.intent} ({self.variant})'


class Feedback(models.Model):
    RATING_CHOICES = [
        ('helpful', 'Helpful'),
        ('not_helpful', 'Not helpful'),
    ]

    history = models.ForeignKey(
        AdaptationHistory,
        on_delete=models.CASCADE,
        related_name='feedback_items',
    )
    rating = models.CharField(max_length=16, choices=RATING_CHOICES)
    comment = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'Feedback({self.history_id}: {self.rating})'


class UserPreference(models.Model):
    FONT_CHOICES = [('small', 'A-'), ('medium', 'A'), ('large', 'A+')]

    guest_id = models.CharField(max_length=128, unique=True, db_index=True)
    font_size = models.CharField(max_length=16, choices=FONT_CHOICES, default='medium')
    high_contrast = models.BooleanField(default=False)
    simplified = models.BooleanField(default=False)
    reduced_motion = models.BooleanField(default=False)
    large_buttons = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f'UserPreference({self.guest_id})'


class EmailOtp(models.Model):
    email = models.EmailField(db_index=True)
    code = models.CharField(max_length=6)
    attempts = models.IntegerField(default=0)
    verified = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
