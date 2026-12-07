"""FastAPI routes for Phase 4: Sales Report & Analytics Workspace (Pandas + Excel/PDF export)."""
import io
from typing import Any

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .models import User
from .security import get_current_user

router = APIRouter(prefix='/api/sales')

# Clearly labelled sample retail dataset used before a user uploads their own CSV/Excel file.
SAMPLE_SALES_ROWS: list[dict[str, Any]] = [
    {'date': '2026-01-12', 'month': 'Jan 2026', 'region': 'North', 'category': 'Electronics', 'product': 'AeroBook Pro 14', 'units_sold': 18, 'revenue': 1170000.0, 'profit': 210600.0},
    {'date': '2026-01-20', 'month': 'Jan 2026', 'region': 'South', 'category': 'Accessories', 'product': 'USB-C Dock Hub', 'units_sold': 64, 'revenue': 224000.0, 'profit': 67200.0},
    {'date': '2026-01-26', 'month': 'Jan 2026', 'region': 'West', 'category': 'Software', 'product': 'CloudSync Suite', 'units_sold': 45, 'revenue': 270000.0, 'profit': 189000.0},
    {'date': '2026-02-08', 'month': 'Feb 2026', 'region': 'East', 'category': 'Electronics', 'product': 'NovaPad X1', 'units_sold': 22, 'revenue': 990000.0, 'profit': 168300.0},
    {'date': '2026-02-15', 'month': 'Feb 2026', 'region': 'North', 'category': 'Home Office', 'product': 'ErgoChair Mesh', 'units_sold': 30, 'revenue': 450000.0, 'profit': 135000.0},
    {'date': '2026-02-22', 'month': 'Feb 2026', 'region': 'South', 'category': 'Accessories', 'product': 'MechKey Pro', 'units_sold': 52, 'revenue': 260000.0, 'profit': 83200.0},
    {'date': '2026-03-05', 'month': 'Mar 2026', 'region': 'West', 'category': 'Electronics', 'product': 'AeroBook Pro 14', 'units_sold': 24, 'revenue': 1560000.0, 'profit': 280800.0},
    {'date': '2026-03-14', 'month': 'Mar 2026', 'region': 'East', 'category': 'Software', 'product': 'CloudSync Suite', 'units_sold': 58, 'revenue': 348000.0, 'profit': 243600.0},
    {'date': '2026-03-21', 'month': 'Mar 2026', 'region': 'North', 'category': 'Accessories', 'product': '4K Webcam Ultra', 'units_sold': 40, 'revenue': 240000.0, 'profit': 72000.0},
    {'date': '2026-04-06', 'month': 'Apr 2026', 'region': 'South', 'category': 'Electronics', 'product': 'PixelPulse 9', 'units_sold': 31, 'revenue': 1240000.0, 'profit': 223200.0},
    {'date': '2026-04-16', 'month': 'Apr 2026', 'region': 'West', 'category': 'Home Office', 'product': 'Standing Desk Duo', 'units_sold': 19, 'revenue': 475000.0, 'profit': 142500.0},
    {'date': '2026-04-25', 'month': 'Apr 2026', 'region': 'East', 'category': 'Accessories', 'product': 'USB-C Dock Hub', 'units_sold': 70, 'revenue': 245000.0, 'profit': 73500.0},
    {'date': '2026-05-04', 'month': 'May 2026', 'region': 'North', 'category': 'Electronics', 'product': 'AeroBook Pro 14', 'units_sold': 28, 'revenue': 1820000.0, 'profit': 327600.0},
    {'date': '2026-05-15', 'month': 'May 2026', 'region': 'South', 'category': 'Software', 'product': 'AnalyticsFlow Pro', 'units_sold': 42, 'revenue': 420000.0, 'profit': 315000.0},
    {'date': '2026-05-24', 'month': 'May 2026', 'region': 'West', 'category': 'Home Office', 'product': 'ErgoChair Mesh', 'units_sold': 35, 'revenue': 525000.0, 'profit': 157500.0},
    {'date': '2026-06-07', 'month': 'Jun 2026', 'region': 'East', 'category': 'Electronics', 'product': 'PixelPulse 9', 'units_sold': 36, 'revenue': 1440000.0, 'profit': 259200.0},
    {'date': '2026-06-18', 'month': 'Jun 2026', 'region': 'North', 'category': 'Electronics', 'product': 'NovaPad X1', 'units_sold': 27, 'revenue': 1215000.0, 'profit': 206550.0},
    {'date': '2026-06-27', 'month': 'Jun 2026', 'region': 'South', 'category': 'Software', 'product': 'AnalyticsFlow Pro', 'units_sold': 50, 'revenue': 500000.0, 'profit': 375000.0},
]

# Per-user in-memory store: { user_id: { 'df': pd.DataFrame, 'dataset_name': str, 'is_sample': bool } }
USER_DATASETS: dict[int, dict[str, Any]] = {}


def _get_sample_df() -> pd.DataFrame:
    return pd.DataFrame(SAMPLE_SALES_ROWS)


def _normalize_dataframe(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Normalize arbitrary CSV/Excel columns into standard sales analytics columns."""
    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    lower_map = {c.lower().replace(' ', '_'): c for c in df.columns}

    def pick_col(candidates: list[str]) -> str | None:
        for cand in candidates:
            if cand in lower_map:
                return lower_map[cand]
        for key, orig in lower_map.items():
            if any(cand in key for cand in candidates):
                return orig
        return None

    date_col = pick_col(['date', 'order_date', 'sale_date', 'timestamp'])
    month_col = pick_col(['month', 'period'])
    product_col = pick_col(['product', 'product_name', 'item', 'sku', 'title'])
    category_col = pick_col(['category', 'segment', 'department', 'type'])
    region_col = pick_col(['region', 'country', 'city', 'territory', 'zone'])
    revenue_col = pick_col(['revenue', 'sales', 'total_sales', 'amount', 'total', 'price'])
    units_col = pick_col(['units_sold', 'units', 'quantity', 'qty', 'orders'])
    profit_col = pick_col(['profit', 'net_profit', 'margin'])

    if revenue_col is None:
        numeric_cols = df.select_dtypes(include='number').columns.tolist()
        if numeric_cols:
            revenue_col = numeric_cols[0]
        else:
            raise HTTPException(
                status_code=400,
                detail='Could not find a numeric revenue/sales/amount column in the uploaded file.',
            )

    out = pd.DataFrame()
    if date_col:
        parsed = pd.to_datetime(df[date_col], errors='coerce')
        out['date'] = parsed.dt.strftime('%Y-%m-%d').fillna(df[date_col].astype(str))
        if month_col:
            out['month'] = df[month_col].astype(str)
        else:
            out['month'] = parsed.dt.strftime('%b %Y').fillna('Period 1')
    elif month_col:
        out['date'] = df[month_col].astype(str)
        out['month'] = df[month_col].astype(str)
    else:
        out['date'] = [f'Row {i + 1}' for i in range(len(df))]
        out['month'] = 'All'

    out['region'] = df[region_col].astype(str).fillna('General') if region_col else 'General'
    out['category'] = df[category_col].astype(str).fillna('General') if category_col else 'General'
    out['product'] = df[product_col].astype(str).fillna('Item') if product_col else [f'Item {i + 1}' for i in range(len(df))]

    out['revenue'] = pd.to_numeric(
        df[revenue_col].astype(str).str.replace(r'[^\d.-]', '', regex=True),
        errors='coerce',
    ).fillna(0.0)

    if units_col:
        out['units_sold'] = pd.to_numeric(df[units_col], errors='coerce').fillna(1).astype(int).clip(lower=1)
    else:
        out['units_sold'] = 1

    if profit_col:
        out['profit'] = pd.to_numeric(
            df[profit_col].astype(str).str.replace(r'[^\d.-]', '', regex=True),
            errors='coerce',
        ).fillna(0.0)
    else:
        out['profit'] = (out['revenue'] * 0.2).round(2)

    return out


def _get_user_dataset(user_id: int) -> dict[str, Any]:
    entry = USER_DATASETS.get(user_id)
    if entry is not None:
        return entry
    return {
        'df': _get_sample_df(),
        'dataset_name': 'Sample Retail Sales 2026 (Demo)',
        'is_sample': True,
    }


def compute_sales_analytics(
    df: pd.DataFrame,
    dataset_name: str,
    is_sample: bool,
    month: str | None = None,
    category: str | None = None,
    region: str | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """Compute Pandas-backed KPIs, chart series, filter options, and table rows."""
    filter_options = {
        'months': df['month'].dropna().astype(str).unique().tolist(),
        'categories': sorted(df['category'].dropna().astype(str).unique().tolist()),
        'regions': sorted(df['region'].dropna().astype(str).unique().tolist()),
    }

    filtered = df.copy()
    if month and month != 'all':
        filtered = filtered[filtered['month'] == month]
    if category and category != 'all':
        filtered = filtered[filtered['category'] == category]
    if region and region != 'all':
        filtered = filtered[filtered['region'] == region]
    if search and search.strip():
        q = search.strip().lower()
        mask = (
            filtered['product'].astype(str).str.lower().str.contains(q, na=False)
            | filtered['category'].astype(str).str.lower().str.contains(q, na=False)
            | filtered['region'].astype(str).str.lower().str.contains(q, na=False)
        )
        filtered = filtered[mask]

    total_revenue = round(float(filtered['revenue'].sum()), 2) if len(filtered) else 0.0
    total_profit = round(float(filtered['profit'].sum()), 2) if len(filtered) else 0.0
    total_units = int(filtered['units_sold'].sum()) if len(filtered) else 0
    row_count = int(len(filtered))
    aov = round(total_revenue / total_units, 2) if total_units > 0 else 0.0
    profit_margin_pct = round((total_profit / total_revenue) * 100, 1) if total_revenue > 0 else 0.0

    # Monthly trend preserving appearance order
    monthly_series: list[dict[str, Any]] = []
    if len(filtered):
        month_order = filtered['month'].drop_duplicates().tolist()
        grouped_m = (
            filtered.groupby('month', as_index=False)[['revenue', 'profit', 'units_sold']]
            .sum()
        )
        grouped_m['__order'] = grouped_m['month'].apply(lambda m: month_order.index(m))
        grouped_m = grouped_m.sort_values('__order').drop(columns=['__order'])
        for _, r in grouped_m.iterrows():
            monthly_series.append({
                'month': str(r['month']),
                'revenue': round(float(r['revenue']), 2),
                'profit': round(float(r['profit']), 2),
                'units_sold': int(r['units_sold']),
            })

    growth_pct: float | None = None
    if len(monthly_series) >= 2 and monthly_series[-2]['revenue'] > 0:
        prev_rev = monthly_series[-2]['revenue']
        curr_rev = monthly_series[-1]['revenue']
        growth_pct = round(((curr_rev - prev_rev) / prev_rev) * 100, 1)

    # Top products by revenue
    top_products: list[dict[str, Any]] = []
    if len(filtered):
        grouped_p = (
            filtered.groupby('product', as_index=False)[['revenue', 'units_sold', 'profit']]
            .sum()
            .sort_values('revenue', ascending=False)
            .head(8)
        )
        for _, r in grouped_p.iterrows():
            top_products.append({
                'product': str(r['product']),
                'revenue': round(float(r['revenue']), 2),
                'units_sold': int(r['units_sold']),
                'profit': round(float(r['profit']), 2),
            })

    # Category share
    category_share: list[dict[str, Any]] = []
    if len(filtered) and total_revenue > 0:
        grouped_c = (
            filtered.groupby('category', as_index=False)['revenue']
            .sum()
            .sort_values('revenue', ascending=False)
        )
        for _, r in grouped_c.iterrows():
            rev = round(float(r['revenue']), 2)
            category_share.append({
                'category': str(r['category']),
                'revenue': rev,
                'share_pct': round((rev / total_revenue) * 100, 1),
            })

    # Region share
    region_share: list[dict[str, Any]] = []
    if len(filtered) and total_revenue > 0:
        grouped_r = (
            filtered.groupby('region', as_index=False)['revenue']
            .sum()
            .sort_values('revenue', ascending=False)
        )
        for _, r in grouped_r.iterrows():
            rev = round(float(r['revenue']), 2)
            region_share.append({
                'region': str(r['region']),
                'revenue': rev,
                'share_pct': round((rev / total_revenue) * 100, 1),
            })

    top_product_name = top_products[0]['product'] if top_products else 'N/A'
    top_region_name = region_share[0]['region'] if region_share else 'N/A'

    table_rows = filtered.head(100).to_dict(orient='records')

    return {
        'dataset_name': dataset_name,
        'is_sample': is_sample,
        'kpis': {
            'total_revenue': total_revenue,
            'total_profit': total_profit,
            'total_units': total_units,
            'row_count': row_count,
            'average_order_value': aov,
            'profit_margin_pct': profit_margin_pct,
            'growth_pct': growth_pct,
            'top_product': top_product_name,
            'top_region': top_region_name,
        },
        'monthly_trend': monthly_series,
        'top_products': top_products,
        'category_share': category_share,
        'region_share': region_share,
        'filter_options': filter_options,
        'table_rows': table_rows,
        'total_rows': row_count,
    }


@router.get('/analytics')
def get_sales_analytics(
    month: str = Query(default='all'),
    category: str = Query(default='all'),
    region: str = Query(default='all'),
    search: str = Query(default=''),
    current_user: User = Depends(get_current_user),
):
    entry = _get_user_dataset(current_user.id)
    return compute_sales_analytics(
        entry['df'],
        entry['dataset_name'],
        entry['is_sample'],
        month=month,
        category=category,
        region=region,
        search=search,
    )


@router.post('/upload')
async def upload_sales_dataset(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    filename = (file.filename or 'dataset.csv').strip()
    lower = filename.lower()
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail='Uploaded file is empty.')

    try:
        if lower.endswith('.csv'):
            raw_df = pd.read_csv(io.BytesIO(raw_bytes))
        elif lower.endswith('.xlsx') or lower.endswith('.xls'):
            raw_df = pd.read_excel(io.BytesIO(raw_bytes))
        else:
            raise HTTPException(status_code=400, detail='Only .csv, .xlsx, and .xls files are supported.')
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f'Could not parse file: {exc}') from exc

    if raw_df.empty:
        raise HTTPException(status_code=400, detail='Uploaded dataset contains no rows.')

    norm_df = _normalize_dataframe(raw_df)
    USER_DATASETS[current_user.id] = {
        'df': norm_df,
        'dataset_name': filename,
        'is_sample': False,
    }
    return compute_sales_analytics(norm_df, filename, is_sample=False)


@router.post('/reset-sample')
def reset_to_sample_dataset(current_user: User = Depends(get_current_user)):
    USER_DATASETS.pop(current_user.id, None)
    entry = _get_user_dataset(current_user.id)
    return compute_sales_analytics(entry['df'], entry['dataset_name'], entry['is_sample'])


@router.get('/export')
def export_sales_report(
    format: str = Query(default='excel', pattern='^(excel|pdf)$'),
    month: str = Query(default='all'),
    category: str = Query(default='all'),
    region: str = Query(default='all'),
    current_user: User = Depends(get_current_user),
):
    entry = _get_user_dataset(current_user.id)
    analytics = compute_sales_analytics(
        entry['df'],
        entry['dataset_name'],
        entry['is_sample'],
        month=month,
        category=category,
        region=region,
    )
    kpis = analytics['kpis']

    if format == 'excel':
        buf = io.BytesIO()
        summary_df = pd.DataFrame([
            {'Metric': 'Dataset', 'Value': analytics['dataset_name']},
            {'Metric': 'Sample Data', 'Value': 'Yes' if analytics['is_sample'] else 'No'},
            {'Metric': 'Total Revenue (INR)', 'Value': kpis['total_revenue']},
            {'Metric': 'Total Profit (INR)', 'Value': kpis['total_profit']},
            {'Metric': 'Units Sold', 'Value': kpis['total_units']},
            {'Metric': 'Average Order Value (INR)', 'Value': kpis['average_order_value']},
            {'Metric': 'Profit Margin (%)', 'Value': kpis['profit_margin_pct']},
            {'Metric': 'Monthly Growth (%)', 'Value': kpis['growth_pct'] if kpis['growth_pct'] is not None else 'N/A'},
            {'Metric': 'Top Product', 'Value': kpis['top_product']},
            {'Metric': 'Top Region', 'Value': kpis['top_region']},
        ])
        rows_df = pd.DataFrame(analytics['table_rows'])
        with pd.ExcelWriter(buf, engine='openpyxl') as writer:
            summary_df.to_excel(writer, sheet_name='Summary_KPIs', index=False)
            rows_df.to_excel(writer, sheet_name='Sales_Data', index=False)
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={'Content-Disposition': 'attachment; filename="webmorph_sales_report.xlsx"'},
        )

    # PDF export via ReportLab
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, title='WebMorph Sales Report')
    styles = getSampleStyleSheet()
    story = [
        Paragraph('WebMorph Sales Analytics Report', styles['Title']),
        Paragraph(f"Dataset: {analytics['dataset_name']}", styles['Normal']),
        Spacer(1, 12),
        Paragraph('Key Performance Indicators', styles['Heading2']),
    ]
    kpi_table_data = [
        ['Metric', 'Value'],
        ['Total Revenue', f"INR {kpis['total_revenue']:,.2f}"],
        ['Total Profit', f"INR {kpis['total_profit']:,.2f}"],
        ['Units Sold', str(kpis['total_units'])],
        ['Average Order Value', f"INR {kpis['average_order_value']:,.2f}"],
        ['Profit Margin', f"{kpis['profit_margin_pct']}%"],
        ['Top Product', str(kpis['top_product'])],
        ['Top Region', str(kpis['top_region'])],
    ]
    kpi_table = Table(kpi_table_data, colWidths=[200, 250])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.extend([kpi_table, Spacer(1, 14), Paragraph('Top Products by Revenue', styles['Heading2'])])

    prod_table_data = [['Product', 'Units Sold', 'Revenue (INR)', 'Profit (INR)']]
    for item in analytics['top_products'][:6]:
        prod_table_data.append([
            item['product'],
            str(item['units_sold']),
            f"{item['revenue']:,.2f}",
            f"{item['profit']:,.2f}",
        ])
    prod_table = Table(prod_table_data, colWidths=[180, 80, 100, 100])
    prod_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0891B2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(prod_table)
    doc.build(story)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type='application/pdf',
        headers={'Content-Disposition': 'attachment; filename="webmorph_sales_report.pdf"'},
    )
