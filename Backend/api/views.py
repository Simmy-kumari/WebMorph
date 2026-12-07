"""API views for WebMorph (AdaptUI)."""
import hashlib
import json
import random
import time
from datetime import timedelta
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import connection
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import Throttled, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from engine.analysis import build_workspace_data, parse_sales_csv
from engine.classifier import classify_prompt_demo
from engine.gemini_client import generate_plan_with_gemini
from engine.signals import extract_context_signals
from engine.validator import validate_and_repair_plan

from .models import AdaptationHistory, EmailOtp, Feedback, UserPreference
from .serializers import (
    AdaptationHistorySerializer,
    AdaptRequestSerializer,
    FeedbackCreateSerializer,
    UserPreferenceSerializer,
)

RATE_LIMIT_PER_MINUTE = 20
MAX_CSV_BYTES = 2 * 1024 * 1024


def _require_guest_id(request) -> str:
    guest_id = (request.headers.get('X-Guest-Id') or '').strip()
    if not guest_id or len(guest_id) > 128:
        raise ValidationError({'detail': 'A valid X-Guest-Id header is required.'})
    return guest_id


def _check_guest_rate_limit(guest_id: str) -> None:
    minute_bucket = int(time.time() // 60)
    key = f'adaptui_rl_{guest_id}_{minute_bucket}'
    count = cache.get(key, 0)
    if count >= RATE_LIMIT_PER_MINUTE:
        raise Throttled(detail='Rate limit exceeded: max 20 AI calls per minute per guest.')
    cache.set(key, count + 1, timeout=70)


class HealthView(APIView):
    def get(self, request):
        db_ok = True
        try:
            connection.ensure_connection()
        except Exception:
            db_ok = False
        gemini_ok = bool(getattr(settings, 'GEMINI_API_KEY', '').strip())
        return Response({
            'status': 'ok' if db_ok else 'degraded',
            'database': 'connected' if db_ok else 'error',
            'gemini_configured': gemini_ok,
            'mode': 'gemini' if gemini_ok else 'demo',
        })


class AdaptView(APIView):
    def post(self, request):
        start = time.perf_counter()
        guest_id = _require_guest_id(request)
        _check_guest_rate_limit(guest_id)

        serializer = AdaptRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        prompt = serializer.validated_data['prompt']
        raw_signals = serializer.validated_data.get('signals') or {}
        force_demo = serializer.validated_data.get('force_demo', False)

        recent_rows = list(AdaptationHistory.objects.filter(guest_id=guest_id)[:3])
        recent_intents = [r.intent for r in recent_rows]

        # Check saved preference & last feedback for variant selection
        preliminary = classify_prompt_demo(prompt)
        preferred_variant = None
        adapted_from_feedback = False
        last_for_intent = (
            AdaptationHistory.objects.filter(guest_id=guest_id, intent=preliminary['intent'])
            .prefetch_related('feedback_items')
            .first()
        )
        if last_for_intent:
            last_fb = last_for_intent.feedback_items.first()
            if last_fb:
                if last_fb.rating == 'not_helpful':
                    preferred_variant = 'B' if last_for_intent.variant == 'A' else 'A'
                    adapted_from_feedback = True
                elif last_fb.rating == 'helpful':
                    preferred_variant = last_for_intent.variant

        signals = extract_context_signals(
            prompt=prompt,
            raw_signals=raw_signals,
            recent_intents=recent_intents,
            preferred_variant=preferred_variant,
        )

        # Cache identical prompt + signals plans to save free-tier quota
        cache_payload = json.dumps(
            {
                'p': prompt,
                'v': signals['viewport'],
                'a': signals['accessibility'],
                'u': signals['urgency'],
                'var': signals['preferred_variant'],
                'd': force_demo,
            },
            sort_keys=True,
        )
        cache_key = 'adaptui_plan_' + hashlib.sha256(cache_payload.encode()).hexdigest()
        plan = cache.get(cache_key)

        if plan is None:
            raw_plan = None if force_demo else generate_plan_with_gemini(prompt, signals)
            if raw_plan is None:
                raw_plan = preliminary
            plan = validate_and_repair_plan(
                raw_plan,
                signals=signals,
                adapted_from_feedback=adapted_from_feedback,
            )
            cache.set(cache_key, plan, timeout=300)

        data = build_workspace_data(plan['intent'], prompt)
        duration_ms = int((time.perf_counter() - start) * 1000)

        history_row = AdaptationHistory.objects.create(
            guest_id=guest_id,
            prompt=prompt,
            intent=plan['intent'],
            plan_json=plan,
            variant=plan['variant'],
            source=plan['source'],
            duration_ms=duration_ms,
        )

        return Response({
            'history_id': history_row.id,
            'plan': plan,
            'data': data,
            'signals': signals['chips'],
            'duration_ms': duration_ms,
        })


class FeedbackView(APIView):
    def post(self, request):
        guest_id = _require_guest_id(request)
        serializer = FeedbackCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        history_row = AdaptationHistory.objects.filter(
            id=serializer.validated_data['history_id'],
            guest_id=guest_id,
        ).first()
        if not history_row:
            return Response({'detail': 'History record not found.'}, status=status.HTTP_404_NOT_FOUND)

        fb = Feedback.objects.create(
            history=history_row,
            rating=serializer.validated_data['rating'],
            comment=serializer.validated_data.get('comment', ''),
        )
        return Response({'id': fb.id, 'rating': fb.rating}, status=status.HTTP_201_CREATED)


class HistoryListView(APIView):
    def get(self, request):
        guest_id = _require_guest_id(request)
        rows = AdaptationHistory.objects.filter(guest_id=guest_id)[:50]
        return Response(AdaptationHistorySerializer(rows, many=True).data)


class HistoryDetailView(APIView):
    def delete(self, request, pk: int):
        guest_id = _require_guest_id(request)
        row = AdaptationHistory.objects.filter(id=pk, guest_id=guest_id).first()
        if not row:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        row.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PreferencesView(APIView):
    def get(self, request):
        guest_id = _require_guest_id(request)
        prefs, _ = UserPreference.objects.get_or_create(guest_id=guest_id)
        return Response(UserPreferenceSerializer(prefs).data)

    def put(self, request):
        guest_id = _require_guest_id(request)
        prefs, _ = UserPreference.objects.get_or_create(guest_id=guest_id)
        serializer = UserPreferenceSerializer(prefs, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class UploadCsvView(APIView):
    def post(self, request):
        _require_guest_id(request)
        uploaded = request.FILES.get('file')
        if not uploaded:
            return Response({'detail': 'No CSV file provided.'}, status=status.HTTP_400_BAD_REQUEST)
        if not uploaded.name.lower().endswith('.csv'):
            return Response({'detail': 'Only .csv files are allowed.'}, status=status.HTTP_400_BAD_REQUEST)
        if uploaded.size > MAX_CSV_BYTES:
            return Response({'detail': 'CSV file exceeds 2 MB limit.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            text = uploaded.read().decode('utf-8-sig')
            data = parse_sales_csv(csv_text=text, is_sample=False)
            return Response({'data': data, 'filename': uploaded.name})
        except Exception as exc:
            return Response({'detail': f'Invalid CSV: {exc}'}, status=status.HTTP_400_BAD_REQUEST)


class ResetDemoView(APIView):
    def post(self, request):
        guest_id = _require_guest_id(request)
        AdaptationHistory.objects.filter(guest_id=guest_id).delete()
        UserPreference.objects.filter(guest_id=guest_id).delete()
        return Response({'status': 'reset_complete'})


class EvaluationView(APIView):
    """Real session evaluation metrics comparing 20-widget static UI vs WebMorph."""

    def get(self, request):
        guest_id = _require_guest_id(request)
        rows = list(AdaptationHistory.objects.filter(guest_id=guest_id))
        total_runs = len(rows)

        if total_runs == 0:
            return Response({
                'total_adaptations': 0,
                'static_widgets_count': 20,
                'avg_adaptive_widgets': 0,
                'avg_irrelevant_hidden': 0,
                'avg_response_ms': 0,
                'satisfaction_rate': None,
                'helpful_count': 0,
                'not_helpful_count': 0,
            })

        avg_widgets = round(sum(len(r.plan_json.get('components', [])) for r in rows) / total_runs, 1)
        avg_hidden = round(max(0.0, 20 - avg_widgets), 1)
        avg_ms = round(sum(r.duration_ms for r in rows) / total_runs)

        fb_qs = Feedback.objects.filter(history__guest_id=guest_id)
        helpful = fb_qs.filter(rating='helpful').count()
        not_helpful = fb_qs.filter(rating='not_helpful').count()
        total_fb = helpful + not_helpful
        satisfaction = round((helpful / total_fb) * 100, 1) if total_fb > 0 else None

        return Response({
            'total_adaptations': total_runs,
            'static_widgets_count': 20,
            'avg_adaptive_widgets': avg_widgets,
            'avg_irrelevant_hidden': avg_hidden,
            'avg_response_ms': avg_ms,
            'satisfaction_rate': satisfaction,
            'helpful_count': helpful,
            'not_helpful_count': not_helpful,
        })


class AuthRegisterView(APIView):
    def post(self, request):
        username = (request.data.get('username') or '').strip()
        email = (request.data.get('email') or '').strip().lower()
        password = request.data.get('password') or ''
        if not username or not email or len(password) < 6:
            return Response(
                {'detail': 'Username, valid email, and password (min 6 chars) are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if User.objects.filter(username=username).exists() or User.objects.filter(email=email).exists():
            return Response({'detail': 'User with this username or email already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, email=email, password=password)
        return Response({'id': user.id, 'username': user.username, 'email': user.email}, status=status.HTTP_201_CREATED)


class AuthLoginView(APIView):
    def post(self, request):
        username_or_email = (request.data.get('username') or '').strip()
        password = request.data.get('password') or ''
        user = authenticate(username=username_or_email, password=password)
        if not user and '@' in username_or_email:
            found = User.objects.filter(email=username_or_email.lower()).first()
            if found:
                user = authenticate(username=found.username, password=password)
        if not user:
            return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({'id': user.id, 'username': user.username, 'email': user.email})


class SendOtpView(APIView):
    def post(self, request):
        email = (request.data.get('email') or '').strip().lower()
        if not email or '@' not in email:
            return Response({'detail': 'Valid email is required.'}, status=status.HTTP_400_BAD_REQUEST)

        recent = EmailOtp.objects.filter(email=email).first()
        if recent and (timezone.now() - recent.created_at).total_seconds() < 30:
            return Response({'detail': 'Please wait 30 seconds before requesting a new OTP.'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        code = f'{random.randint(100000, 999999)}'
        EmailOtp.objects.create(
            email=email,
            code=code,
            expires_at=timezone.now() + timedelta(minutes=5),
        )
        return Response({
            'status': 'otp_sent',
            'email': email,
            'expires_in_seconds': 300,
            'demo_otp_preview': code,
            'note': 'Demo OTP preview shown locally because no SMTP server is configured.',
        })


class VerifyOtpView(APIView):
    def post(self, request):
        email = (request.data.get('email') or '').strip().lower()
        code = (request.data.get('code') or '').strip()
        otp = EmailOtp.objects.filter(email=email, verified=False).first()
        if not otp:
            return Response({'detail': 'No active OTP found for this email.'}, status=status.HTTP_400_BAD_REQUEST)
        if timezone.now() > otp.expires_at:
            return Response({'detail': 'OTP has expired. Please request a new one.'}, status=status.HTTP_400_BAD_REQUEST)
        if otp.attempts >= 3:
            return Response({'detail': 'Maximum verification attempts exceeded.'}, status=status.HTTP_400_BAD_REQUEST)

        otp.attempts += 1
        if otp.code != code:
            otp.save()
            return Response({'detail': 'Invalid OTP code.'}, status=status.HTTP_400_BAD_REQUEST)

        otp.verified = True
        otp.save()
        return Response({'status': 'verified', 'email': email})


class AuthLogoutView(APIView):
    def post(self, request):
        return Response({'status': 'logged_out'})
