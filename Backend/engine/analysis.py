"""Python-computed analytics, root-cause detection, product scoring, and CSV parsing."""
import csv
import io
import re
from collections import Counter, defaultdict
from typing import Any

from .sample_data import (
    PRODUCT_CATALOGUE,
    PYTHON_QUIZ,
    PYTHON_ROADMAP,
    SAMPLE_SALES_CSV,
    SAMPLE_TASKS,
    generate_transactions_day,
    get_event_log,
)


def compute_failed_transactions_analysis() -> dict[str, Any]:
    """Compute root cause, spike window, and related events from deterministic sample transactions."""
    txns = generate_transactions_day()
    failed = [t for t in txns if t['status'] == 'FAILED']
    total_count = len(txns)
    failed_count = len(failed)
    failed_amount = sum(t['amount'] for t in failed)

    by_code = Counter(t['failure_code'] for t in failed)
    by_gateway = Counter(t['gateway'] for t in failed)
    by_hour = Counter(t['hour'] for t in failed)

    dominant_code, dominant_code_count = by_code.most_common(1)[0]
    dominant_gateway, dominant_gw_count = by_gateway.most_common(1)[0]
    spike_hour, spike_count = by_hour.most_common(1)[0]
    dominant_pct = round((dominant_code_count / failed_count) * 100, 1) if failed_count else 0.0

    # Filter & rank related events by closeness in time to spike_hour
    events = get_event_log()
    window_events = [e for e in events if abs(e['hour'] - spike_hour) <= 1]
    window_events.sort(key=lambda e: (abs(e['hour'] - spike_hour), e['timestamp']))

    checklist = [
        {
            'id': 'res-1',
            'label': f'Verify {dominant_gateway} connector timeout config (deploy-cfg-418 at 13:52)',
            'done': False,
        },
        {
            'id': 'res-2',
            'label': f'Increase retry_timeout_ms above 800ms to clear {dominant_code} errors',
            'done': False,
        },
        {
            'id': 'res-3',
            'label': f'Monitor {spike_hour:02d}:00 recovery window & replay {failed_count} failed transactions',
            'done': False,
        },
    ]

    hour_chart = [
        {'name': f'{h:02d}:00', 'failures': count}
        for h, count in sorted(by_hour.items())
    ]

    return {
        'status_banner': {
            'level': 'critical',
            'title': f'Incident Detected: {dominant_code} spike on {dominant_gateway}',
            'detail': f'{failed_count} of {total_count} transactions failed ({dominant_pct}% {dominant_code}). Sample data.',
        },
        'kpi_cards': {
            'label': 'Sample data',
            'items': [
                {'label': 'Failed Transactions', 'value': str(failed_count)},
                {'label': 'Failure Rate', 'value': f'{round((failed_count / total_count) * 100, 1)}%'},
                {'label': 'Impacted Volume', 'value': f'₹{failed_amount:,}'},
                {'label': 'Peak Spike Hour', 'value': f'{spike_hour:02d}:00'},
            ],
        },
        'data_table': {
            'label': 'Sample data',
            'columns': ['ID', 'Timestamp', 'Gateway', 'Code', 'Amount (₹)'],
            'rows': [
                {
                    'id': t['id'],
                    'timestamp': t['timestamp'],
                    'gateway': t['gateway'],
                    'code': t['failure_code'],
                    'amount': t['amount'],
                }
                for t in failed
            ],
        },
        'root_cause_panel': {
            'label': 'Computed from Sample data',
            'dominant_code': dominant_code,
            'dominant_gateway': dominant_gateway,
            'dominant_percentage': dominant_pct,
            'spike_hour': f'{spike_hour:02d}:00',
            'spike_count': spike_count,
            'summary': (
                f'{dominant_pct}% of failures ({dominant_code_count}/{failed_count}) are '
                f'{dominant_code} concentrated on {dominant_gateway} at {spike_hour:02d}:00.'
            ),
            'by_code': dict(by_code),
            'by_gateway': dict(by_gateway),
        },
        'bar_chart': {
            'label': 'Failures by Hour (Sample data)',
            'dataKey': 'failures',
            'items': hour_chart,
        },
        'related_events_list': {
            'label': 'Sample event log',
            'items': window_events,
        },
        'timeline': {
            'label': 'Incident Timeline (Sample data)',
            'items': window_events,
        },
        'resolution_checklist': {
            'title': f'Recommended Resolution ({dominant_code})',
            'items': checklist,
        },
    }


def _extract_budget_and_category(prompt: str) -> tuple[str, int, str]:
    lower = (prompt or '').lower()
    category = 'phone' if any(w in lower for w in ('phone', 'smartphone', 'mobile')) else 'laptop'

    budget_match = re.search(r'(?:under|below|max|₹|rs\.?)\s*([\d,]+)', lower)
    if budget_match:
        budget = int(budget_match.group(1).replace(',', ''))
    else:
        budget = 35000 if category == 'phone' else 70000

    use_case = 'college'
    for candidate in ('programming', 'gaming', 'photography', 'office', 'college'):
        if candidate in lower:
            use_case = candidate
            break
    return category, budget, use_case


def compute_product_comparison_data(prompt: str) -> dict[str, Any]:
    """Return sample catalogue, pre-set filters, and Python-scored recommendations."""
    category, budget, use_case = _extract_budget_and_category(prompt)
    items = [p for p in PRODUCT_CATALOGUE if p['category'] == category]
    within_budget = [p for p in items if p['price'] <= budget] or items

    def score_overall(p: dict) -> float:
        use_bonus = 1.5 if use_case in p.get('use_cases', []) else 0.0
        return p['rating'] * 2 + (p['ram'] / 8) + use_bonus - (p['price'] / 100000)

    def score_perf(p: dict) -> float:
        return (p['ram'] * 2) + p['rating']

    best_overall = max(within_budget, key=score_overall)
    best_budget = min(within_budget, key=lambda p: p['price'])
    best_perf = max(within_budget, key=score_perf)

    recs = {
        'best_overall': {
            'id': best_overall['id'],
            'name': best_overall['name'],
            'price': best_overall['price'],
            'reason': f'Highest combined rating ({best_overall["rating"]}) and {use_case} fit under ₹{budget:,}.',
        },
        'best_budget': {
            'id': best_budget['id'],
            'name': best_budget['name'],
            'price': best_budget['price'],
            'reason': f'Lowest price at ₹{best_budget["price"]:,} with {best_budget["ram"]}GB RAM.',
        },
        'best_performance': {
            'id': best_perf['id'],
            'name': best_perf['name'],
            'price': best_perf['price'],
            'reason': f'Strongest memory & processor pairing ({best_perf["ram"]}GB, {best_perf["processor"]}).',
        },
    }

    return {
        'filter_bar': {
            'category': category,
            'initial_budget': budget,
            'initial_use_case': use_case,
            'brands': sorted({p['brand'] for p in items}),
            'label': 'Sample data, not live prices',
        },
        'product_cards': {
            'label': 'Sample data, not live prices',
            'category': category,
            'products': items,
        },
        'compare_tray': {'max_items': 3},
        'comparison_table': {'label': 'Sample data, not live prices', 'products': items},
        'recommendation_card': recs,
        'pros_cons': {'products': items[:3]},
        'summary_panel': {
            'title': f'{category.title()} Guide (≤ ₹{budget:,})',
            'text': f'Showing {len(items)} sample {category}s pre-filtered for {use_case}.',
        },
    }


def parse_sales_csv(csv_text: str | None = None, is_sample: bool = True) -> dict[str, Any]:
    """Parse CSV (date, product, quantity, revenue) with Python's csv module and compute KPIs."""
    text = csv_text if csv_text is not None else SAMPLE_SALES_CSV
    reader = csv.DictReader(io.StringIO(text.strip()))
    required_cols = {'date', 'product', 'quantity', 'revenue'}
    if not reader.fieldnames or not required_cols.issubset({c.strip().lower() for c in reader.fieldnames}):
        raise ValueError('CSV must contain columns: date, product, quantity, revenue')

    rows: list[dict[str, Any]] = []
    monthly_rev: dict[str, float] = defaultdict(float)
    product_rev: dict[str, float] = defaultdict(float)

    for raw in reader:
        norm = {k.strip().lower(): (v or '').strip() for k, v in raw.items() if k}
        qty = int(norm['quantity'])
        rev = float(norm['revenue'])
        date_str = norm['date']
        month_key = date_str[:7] if len(date_str) >= 7 else date_str
        rows.append({
            'date': date_str,
            'product': norm['product'],
            'quantity': qty,
            'revenue': rev,
        })
        monthly_rev[month_key] += rev
        product_rev[norm['product']] += rev

    if not rows:
        raise ValueError('CSV file contains no data rows.')

    total_revenue = sum(r['revenue'] for r in rows)
    total_orders = sum(r['quantity'] for r in rows)
    avg_order_value = round(total_revenue / total_orders, 2) if total_orders else 0.0

    sorted_months = sorted(monthly_rev.items())
    monthly_trend = [{'name': m, 'revenue': round(v, 2)} for m, v in sorted_months]

    growth_pct = 0.0
    if len(sorted_months) >= 2 and sorted_months[0][1] > 0:
        first_v = sorted_months[0][1]
        last_v = sorted_months[-1][1]
        growth_pct = round(((last_v - first_v) / first_v) * 100, 1)

    best_sellers = [
        {'name': prod, 'revenue': round(rev, 2)}
        for prod, rev in sorted(product_rev.items(), key=lambda x: x[1], reverse=True)[:5]
    ]

    label = 'Sample data' if is_sample else 'Uploaded CSV'

    return {
        'status_banner': {
            'level': 'info',
            'title': f'Sales Report Ready ({label})',
            'detail': f'Parsed {len(rows)} rows across {len(sorted_months)} period(s).',
        },
        'kpi_cards': {
            'label': label,
            'items': [
                {'label': 'Total Revenue', 'value': f'₹{total_revenue:,.0f}'},
                {'label': 'Units Sold', 'value': str(total_orders)},
                {'label': 'Avg Unit Value', 'value': f'₹{avg_order_value:,.0f}'},
                {'label': 'Period Growth', 'value': f'{growth_pct:+.1f}%'},
            ],
        },
        'line_chart': {'label': f'Monthly Trend ({label})', 'dataKey': 'revenue', 'items': monthly_trend},
        'bar_chart': {'label': f'Best Sellers ({label})', 'dataKey': 'revenue', 'items': best_sellers},
        'pie_chart': {'label': f'Revenue Share ({label})', 'dataKey': 'revenue', 'items': best_sellers},
        'summary_panel': {
            'title': 'Executive Summary',
            'text': (
                f'Top product: {best_sellers[0]["name"]} (₹{best_sellers[0]["revenue"]:,.0f}). '
                f'Overall trend: {growth_pct:+.1f}% across {len(sorted_months)} period(s).'
            ),
        },
        'data_table': {
            'label': label,
            'columns': ['Date', 'Product', 'Quantity', 'Revenue (₹)'],
            'rows': rows,
        },
    }


def build_workspace_data(intent: str, prompt: str) -> dict[str, Any]:
    """Dispatch real Python-computed workspace data for the given intent."""
    if intent == 'investigate_issue':
        return compute_failed_transactions_analysis()
    if intent == 'compare_products':
        return compute_product_comparison_data(prompt)
    if intent == 'analyze_report':
        return parse_sales_csv(is_sample=True)
    if intent == 'learn_topic':
        return {
            'learning_roadmap': {'topic': prompt or 'Python Fundamentals', 'steps': PYTHON_ROADMAP, 'label': 'Sample data'},
            'progress_tracker': {'total': len(PYTHON_ROADMAP), 'completed': 1},
            'quiz_card': {'questions': PYTHON_QUIZ},
            'notes_panel': {'initial_notes': 'Python uses indentation to define code blocks.'},
            'summary_panel': {'title': 'Study Summary', 'text': 'Complete all 4 modules and test yourself with the quiz.'},
        }
    if intent == 'manage_tasks':
        return {
            'task_list': {'tasks': SAMPLE_TASKS, 'label': 'Sample data'},
            'progress_tracker': {'total': len(SAMPLE_TASKS), 'completed': 1},
            'schedule_view': {'items': SAMPLE_TASKS},
            'summary_panel': {'title': 'Today Focus', 'text': 'Prioritize High-urgency tasks before afternoon standup.'},
            'quick_actions': {'actions': ['Add urgent task', 'Filter High priority', 'Mark top task done']},
        }
    return {
        'status_banner': {
            'level': 'info',
            'title': 'Simplified Mode Active',
            'detail': 'Minimal interface with large controls and essential actions only.',
        },
        'quick_actions': {
            'actions': [
                "Investigate today's failed transactions",
                'Compare laptops under 60000 for programming',
                'Prepare a monthly sales report',
                'Organize my daily tasks',
            ],
        },
        'summary_panel': {
            'title': 'Focused Workspace',
            'text': 'Pick one primary action above or describe your goal in plain language.',
        },
    }
