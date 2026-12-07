"""Verify all 6 demo prompts and signal adaptations through the WebMorph engine."""
from django.core.management.base import BaseCommand

from engine.classifier import classify_prompt_demo
from engine.recipes import RECIPES
from engine.schema import ALLOWED_COMPONENTS
from engine.signals import extract_context_signals
from engine.validator import validate_and_repair_plan

DEMO_CASES = [
    ("Investigate today's failed transactions", 'investigate_issue', 4),
    ('Compare laptops under 60000 for programming', 'compare_products', 3),
    ('Prepare a monthly sales report', 'analyze_report', 3),
    ('Help me learn Python', 'learn_topic', 3),
    ('Organize my daily tasks', 'manage_tasks', 3),
    ('Show me a simple interface', 'quick_action', 2),
]


class Command(BaseCommand):
    help = 'Runs the 6 demo prompts through the engine in demo mode and prints PASS/FAIL.'

    def handle(self, *args, **options):
        allowed = set(ALLOWED_COMPONENTS)
        all_passed = True

        for prompt, expected_intent, expected_steps in DEMO_CASES:
            raw = classify_prompt_demo(prompt)
            signals = extract_context_signals(prompt, {'viewport': 'desktop'})
            plan = validate_and_repair_plan(raw, signals=signals)

            comp_ids = {c['id'] for c in plan['components']}
            required = set(RECIPES[expected_intent]['required_components'])
            unknown = comp_ids - allowed

            ok = (
                plan['intent'] == expected_intent
                and len(plan['workflow']) == expected_steps
                and required.issubset(comp_ids)
                and not unknown
            )
            status_str = 'PASS' if ok else 'FAIL'
            if not ok:
                all_passed = False

            self.stdout.write(
                f'[{status_str}] "{prompt}" -> intent={plan["intent"]}, '
                f'steps={len(plan["workflow"])}, components={len(comp_ids)}'
            )
            if expected_intent == 'investigate_issue':
                step_names = [s['label'] for s in plan['workflow']]
                self.stdout.write(f'       Workflow steps: {" -> ".join(step_names)}')

        # Verify mobile signal and urgency word alter the plan
        mobile_sig = extract_context_signals('Prepare a monthly sales report', {'viewport': 'mobile'})
        mobile_plan = validate_and_repair_plan(classify_prompt_demo('Prepare a monthly sales report'), signals=mobile_sig)
        mobile_ok = mobile_plan['density'] == 'compact' and any('Mobile' in a for a in mobile_plan['adaptations'])

        urgent_prompt = 'Urgent: prepare a monthly sales report now'
        urgent_sig = extract_context_signals(urgent_prompt, {'viewport': 'desktop'})
        urgent_plan = validate_and_repair_plan(classify_prompt_demo(urgent_prompt), signals=urgent_sig)
        urgent_ok = len(urgent_plan['components']) <= 5 and any('Urgency' in a for a in urgent_plan['adaptations'])

        self.stdout.write(f'[{"PASS" if mobile_ok else "FAIL"}] Mobile signal forces compact density')
        self.stdout.write(f'[{"PASS" if urgent_ok else "FAIL"}] Urgency signal trims optional components')

        if not (all_passed and mobile_ok and urgent_ok):
            raise SystemExit(1)
