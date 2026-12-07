"""Stage 1-4 automated tests for WebMorph (AdaptUI) engine and API."""
from unittest.mock import MagicMock, patch
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from engine.analysis import compute_failed_transactions_analysis, compute_product_comparison_data, parse_sales_csv
from engine.classifier import classify_prompt_demo
from engine.gemini_client import generate_plan_with_gemini
from engine.signals import extract_context_signals
from engine.validator import validate_and_repair_plan


class EngineAndApiTests(APITestCase):
    def setUp(self):
        cache.clear()

    def test_health_endpoint(self):
        resp = self.client.get('/api/health/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['status'], 'ok')
        self.assertIn(resp.data['mode'], ('gemini', 'demo'))

    def test_classifier_all_six_intents_and_vague(self):
        cases = [
            ("Investigate today's failed transactions", 'investigate_issue'),
            ('Compare laptops under 60000 for programming', 'compare_products'),
            ('Prepare a monthly sales report', 'analyze_report'),
            ('Help me learn Python', 'learn_topic'),
            ('Organize my daily tasks', 'manage_tasks'),
            ('Show me a simple interface', 'quick_action'),
        ]
        for prompt, expected in cases:
            res = classify_prompt_demo(prompt)
            self.assertEqual(res['intent'], expected)
            self.assertGreaterEqual(res['confidence'], 0.5)

        vague = classify_prompt_demo('hello xyz unknown')
        self.assertLess(vague['confidence'], 0.5)
        self.assertIsNotNone(vague['follow_up_question'])

    def test_validator_repairs_invalid_plan(self):
        broken = {
            'intent': 'made_up_intent',
            'confidence': 4.2,
            'components': [{'id': 'evil_xss_widget', 'priority': 1}],
            'density': 'ultra_dense',
        }
        signals = extract_context_signals('Show me a simple interface', {'viewport': 'mobile'})
        repaired = validate_and_repair_plan(broken, signals=signals)
        self.assertEqual(repaired['intent'], 'quick_action')
        self.assertEqual(repaired['density'], 'compact')
        self.assertEqual(repaired['confidence'], 1.0)
        comp_ids = [c['id'] for c in repaired['components']]
        self.assertNotIn('evil_xss_widget', comp_ids)
        self.assertIn('quick_actions', comp_ids)
        self.assertTrue(any(c['slot'] == 'primary' for c in repaired['components']))

    def test_root_cause_finds_planted_incident(self):
        data = compute_failed_transactions_analysis()
        rc = data['root_cause_panel']
        self.assertEqual(rc['dominant_code'], 'GATEWAY_TIMEOUT')
        self.assertEqual(rc['dominant_gateway'], 'AxisPay')
        self.assertEqual(rc['spike_hour'], '14:00')
        self.assertGreater(rc['dominant_percentage'], 50.0)
        self.assertTrue(len(data['related_events_list']['items']) >= 1)

    def test_product_recommendation_scoring(self):
        data = compute_product_comparison_data('Compare laptops under 60000 for programming')
        self.assertEqual(data['filter_bar']['initial_budget'], 60000)
        self.assertEqual(data['filter_bar']['initial_use_case'], 'programming')
        recs = data['recommendation_card']
        self.assertIn('best_overall', recs)
        self.assertIn('best_budget', recs)
        self.assertIn('best_performance', recs)
        self.assertLessEqual(recs['best_budget']['price'], 60000)

    def test_csv_parsing_and_invalid_input(self):
        csv_text = 'date,product,quantity,revenue\n2026-10-01,Aster Book 14,2,100000\n2026-11-01,Aster Book 14,3,150000\n'
        parsed = parse_sales_csv(csv_text, is_sample=False)
        self.assertEqual(parsed['kpi_cards']['items'][0]['value'], '₹250,000')
        self.assertEqual(parsed['kpi_cards']['items'][3]['value'], '+50.0%')

        # Upload CSV endpoint validation
        bad_file = SimpleUploadedFile('notes.txt', b'hello', content_type='text/plain')
        resp = self.client.post(
            '/api/upload-csv/',
            {'file': bad_file},
            HTTP_X_GUEST_ID='guest-csv-1',
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_empty_and_oversized_prompt(self):
        headers = {'HTTP_X_GUEST_ID': 'guest-val-1'}
        empty_resp = self.client.post('/api/adapt/', {'prompt': ''}, format='json', **headers)
        self.assertEqual(empty_resp.status_code, status.HTTP_400_BAD_REQUEST)

        long_resp = self.client.post('/api/adapt/', {'prompt': 'a' * 501}, format='json', **headers)
        self.assertEqual(long_resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_guest_isolation_and_rate_limit(self):
        guest_a = {'HTTP_X_GUEST_ID': 'guest-iso-a'}
        guest_b = {'HTTP_X_GUEST_ID': 'guest-iso-b'}

        adapt_resp = self.client.post(
            '/api/adapt/',
            {'prompt': "Investigate today's failed transactions", 'force_demo': True},
            format='json',
            **guest_a,
        )
        self.assertEqual(adapt_resp.status_code, status.HTTP_200_OK)
        hist_id = adapt_resp.data['history_id']

        self.assertEqual(len(self.client.get('/api/history/', **guest_a).data), 1)
        self.assertEqual(len(self.client.get('/api/history/', **guest_b).data), 0)
        self.assertEqual(
            self.client.delete(f'/api/history/{hist_id}/', **guest_b).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Rate limit (20/min/guest)
        rl_guest = {'HTTP_X_GUEST_ID': 'guest-rl-test'}
        for _ in range(20):
            r = self.client.post('/api/adapt/', {'prompt': 'Organize my daily tasks', 'force_demo': True}, format='json', **rl_guest)
            self.assertEqual(r.status_code, status.HTTP_200_OK)
        blocked = self.client.post('/api/adapt/', {'prompt': 'Organize my daily tasks', 'force_demo': True}, format='json', **rl_guest)
        self.assertEqual(blocked.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    @override_settings(GEMINI_API_KEY='fake-key', GEMINI_MODEL='m1', GEMINI_MODELS=['m1', 'm2'])
    @patch('engine.gemini_client.genai.Client')
    def test_gemini_model_fallback_on_404_or_429(self, mock_client_cls):
        mock_client = MagicMock()
        mock_client_cls.return_value = mock_client

        ok_resp = MagicMock()
        ok_resp.text = (
            '{"intent":"learn_topic","confidence":0.95,"title":"Learn Python",'
            '"summary":"Guided Python path.","components":[{"id":"learning_roadmap","priority":1}],'
            '"density":"comfortable","explanation":{"why":"Matches learning goal","added":[],'
            '"removed":[],"how_it_helps":"Structured steps."},"follow_up_question":null}'
        )
        mock_client.models.generate_content.side_effect = [
            Exception('404 NOT_FOUND'),
            ok_resp,
        ]

        res = generate_plan_with_gemini('Help me learn Python', {'viewport': 'desktop'})
        self.assertIsNotNone(res)
        self.assertEqual(res['source'], 'gemini')
        self.assertEqual(res['intent'], 'learn_topic')
        self.assertEqual(mock_client.models.generate_content.call_count, 2)

    @patch('api.views.generate_plan_with_gemini')
    def test_adapt_caches_identical_prompt_plus_signals(self, mock_gemini):
        mock_gemini.return_value = {
            'intent': 'manage_tasks',
            'confidence': 0.91,
            'title': 'Tasks',
            'summary': 'Daily tasks.',
            'components': [{'id': 'task_list', 'priority': 1}],
            'density': 'compact',
            'explanation': {'why': 'Task goal', 'how_it_helps': 'Focused'},
            'source': 'gemini',
        }
        headers = {'HTTP_X_GUEST_ID': 'guest-cache-1'}
        payload = {'prompt': 'Organize my daily tasks', 'signals': {'viewport': 'desktop'}}

        r1 = self.client.post('/api/adapt/', payload, format='json', **headers)
        r2 = self.client.post('/api/adapt/', payload, format='json', **headers)
        self.assertEqual(r1.status_code, status.HTTP_200_OK)
        self.assertEqual(r2.status_code, status.HTTP_200_OK)
        self.assertEqual(mock_gemini.call_count, 1)

    def test_feedback_not_helpful_switches_variant(self):
        headers = {'HTTP_X_GUEST_ID': 'guest-fb-adapt'}
        r1 = self.client.post(
            '/api/adapt/',
            {'prompt': 'Prepare a monthly sales report', 'force_demo': True},
            format='json',
            **headers,
        )
        self.assertEqual(r1.data['plan']['variant'], 'A')

        fb = self.client.post(
            '/api/feedback/',
            {'history_id': r1.data['history_id'], 'rating': 'not_helpful', 'comment': 'Too busy'},
            format='json',
            **headers,
        )
        self.assertEqual(fb.status_code, status.HTTP_201_CREATED)

        r2 = self.client.post(
            '/api/adapt/',
            {'prompt': 'Prepare a monthly sales report', 'force_demo': True},
            format='json',
            **headers,
        )
        self.assertEqual(r2.data['plan']['variant'], 'B')
        self.assertIn('Adapted because of your earlier feedback', r2.data['plan']['explanation']['why'])

    def test_evaluation_and_pinned_components(self):
        headers = {'HTTP_X_GUEST_ID': 'guest-eval-1'}
        r = self.client.post(
            '/api/adapt/',
            {
                'prompt': 'Organize my daily tasks',
                'signals': {'viewport': 'desktop', 'pinned_components': ['notes_panel']},
                'force_demo': True,
            },
            format='json',
            **headers,
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        comp_ids = [c['id'] for c in r.data['plan']['components']]
        self.assertIn('notes_panel', comp_ids)

        ev = self.client.get('/api/evaluation/', **headers)
        self.assertEqual(ev.status_code, status.HTTP_200_OK)
        self.assertEqual(ev.data['total_adaptations'], 1)
        self.assertEqual(ev.data['static_widgets_count'], 20)

    def test_auth_register_login_otp_and_logout(self):
        reg = self.client.post(
            '/api/auth/register/',
            {'username': 'judge1', 'email': 'judge1@example.com', 'password': 'Password123!'},
            format='json',
        )
        self.assertEqual(reg.status_code, status.HTTP_201_CREATED)

        login = self.client.post(
            '/api/auth/login/',
            {'username': 'judge1', 'password': 'Password123!'},
            format='json',
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK)

        otp_send = self.client.post('/api/auth/send-otp/', {'email': 'judge1@example.com'}, format='json')
        self.assertEqual(otp_send.status_code, status.HTTP_200_OK)
        code = otp_send.data['demo_otp_preview']

        otp_verify = self.client.post(
            '/api/auth/verify-otp/',
            {'email': 'judge1@example.com', 'code': code},
            format='json',
        )
        self.assertEqual(otp_verify.status_code, status.HTTP_200_OK)
        self.assertEqual(otp_verify.data['status'], 'verified')

        logout = self.client.post('/api/auth/logout/')
        self.assertEqual(logout.status_code, status.HTTP_200_OK)
