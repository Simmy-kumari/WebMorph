"""Product Search, Comparison & Transparent Recommendation API (Phase 3)."""
from typing import Any
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from .models import User
from .security import get_current_user

router = APIRouter(prefix='/api/products')

# Clearly labelled sample catalogue (fictional models, INR prices)
PRODUCT_CATALOGUE: list[dict[str, Any]] = [
    # 8 Laptops
    {
        'id': 'aster-book-14',
        'name': 'Aster Book 14',
        'brand': 'Aster',
        'category': 'laptop',
        'price': 57990,
        'seller': 'Aster Direct (Sample)',
        'rating': 4.7,
        'review_count': 412,
        'processor': 'Ryzen 7 7840U',
        'ram': 16,
        'storage': '512GB NVMe SSD',
        'gpu': 'Radeon 780M Integrated',
        'display': '14" IPS FHD+',
        'battery': '13 hrs',
        'battery_hours': 13,
        'warranty': '1 Year Onsite',
        'use_cases': ['programming', 'college', 'office'],
        'pros': ['Strong multi-core compile speed', 'All-day 13h battery life'],
        'cons': ['Only 2 USB-C ports', 'No dedicated GPU'],
        'is_sample': True,
    },
    {
        'id': 'kestrel-dev-15',
        'name': 'Kestrel Dev 15',
        'brand': 'Kestrel',
        'category': 'laptop',
        'price': 54490,
        'seller': 'Kestrel Store (Sample)',
        'rating': 4.5,
        'review_count': 285,
        'processor': 'Core i5-13420H',
        'ram': 16,
        'storage': '512GB NVMe SSD',
        'gpu': 'Intel Iris Xe',
        'display': '15.6" IPS 120Hz',
        'battery': '10 hrs',
        'battery_hours': 10,
        'warranty': '1 Year Carry-in',
        'use_cases': ['programming', 'college', 'office'],
        'pros': ['120Hz anti-glare display', 'Comfortable full-travel keyboard'],
        'cons': ['720p webcam', '1.62 kg chassis'],
        'is_sample': True,
    },
    {
        'id': 'vortex-work-16',
        'name': 'Vortex Work 16',
        'brand': 'Vortex',
        'category': 'laptop',
        'price': 66990,
        'seller': 'Vortex India (Sample)',
        'rating': 4.6,
        'review_count': 194,
        'processor': 'Core i7-1360P',
        'ram': 16,
        'storage': '512GB NVMe SSD',
        'gpu': 'Intel Iris Xe',
        'display': '16" 16:10 IPS',
        'battery': '12 hrs',
        'battery_hours': 12,
        'warranty': '2 Years Onsite',
        'use_cases': ['programming', 'office'],
        'pros': ['Tall 16:10 coding screen', '2-year onsite warranty'],
        'cons': ['60Hz refresh rate', 'Larger 16-inch footprint'],
        'is_sample': True,
    },
    {
        'id': 'zenith-pro-14',
        'name': 'Zenith Pro 14',
        'brand': 'Zenith',
        'category': 'laptop',
        'price': 74990,
        'seller': 'Zenith Hub (Sample)',
        'rating': 4.8,
        'review_count': 318,
        'processor': 'Core Ultra 5 125H',
        'ram': 32,
        'storage': '1TB NVMe SSD',
        'gpu': 'Intel Arc Graphics',
        'display': '14" 2.8K OLED',
        'battery': '14 hrs',
        'battery_hours': 14,
        'warranty': '1 Year Onsite',
        'use_cases': ['programming', 'office'],
        'pros': ['32GB RAM for Docker & VMs', 'Vibrant 2.8K OLED panel'],
        'cons': ['Above ₹70,000 budget', 'Glossy screen outdoors'],
        'is_sample': True,
    },
    {
        'id': 'orbit-air-13',
        'name': 'Orbit Air 13',
        'brand': 'Orbit',
        'category': 'laptop',
        'price': 48990,
        'seller': 'Orbit Retail (Sample)',
        'rating': 4.4,
        'review_count': 510,
        'processor': 'Ryzen 5 7535U',
        'ram': 16,
        'storage': '512GB SSD',
        'gpu': 'Radeon 660M',
        'display': '13.3" IPS FHD',
        'battery': '12 hrs',
        'battery_hours': 12,
        'warranty': '1 Year Standard',
        'use_cases': ['college', 'office', 'programming'],
        'pros': ['Ultra-light 1.15 kg', '16GB RAM under ₹50,000'],
        'cons': ['Smaller 13.3" screen', 'Soldered RAM'],
        'is_sample': True,
    },
    {
        'id': 'cobalt-forge-15',
        'name': 'Cobalt Forge 15',
        'brand': 'Cobalt',
        'category': 'laptop',
        'price': 79990,
        'seller': 'Cobalt Gaming (Sample)',
        'rating': 4.6,
        'review_count': 241,
        'processor': 'Ryzen 7 7735HS',
        'ram': 16,
        'storage': '1TB NVMe SSD',
        'gpu': 'RTX 4050 6GB',
        'display': '15.6" 144Hz IPS',
        'battery': '6 hrs',
        'battery_hours': 6,
        'warranty': '1 Year Onsite',
        'use_cases': ['gaming', 'programming'],
        'pros': ['Dedicated RTX 4050 GPU', '1TB fast NVMe storage'],
        'cons': ['6-hour battery life', 'Heavy 2.15 kg weight'],
        'is_sample': True,
    },
    {
        'id': 'lumen-study-14',
        'name': 'Lumen Study 14',
        'brand': 'Lumen',
        'category': 'laptop',
        'price': 36990,
        'seller': 'Lumen Direct (Sample)',
        'rating': 4.1,
        'review_count': 620,
        'processor': 'Core i3-1315U',
        'ram': 8,
        'storage': '512GB SSD',
        'gpu': 'Intel UHD',
        'display': '14" FHD',
        'battery': '11 hrs',
        'battery_hours': 11,
        'warranty': '1 Year Standard',
        'use_cases': ['college', 'office'],
        'pros': ['Budget-friendly price', 'Quiet fanless cooling'],
        'cons': ['8GB RAM only', 'Not for heavy workloads'],
        'is_sample': True,
    },
    {
        'id': 'nimbus-lite-14',
        'name': 'Nimbus Lite 14',
        'brand': 'Nimbus',
        'category': 'laptop',
        'price': 44990,
        'seller': 'Nimbus Open (Sample)',
        'rating': 4.3,
        'review_count': 175,
        'processor': 'Ryzen 5 7520U',
        'ram': 16,
        'storage': '512GB SSD',
        'gpu': 'Radeon 610M',
        'display': '14" FHD IPS',
        'battery': '10 hrs',
        'battery_hours': 10,
        'warranty': '1 Year Standard',
        'use_cases': ['programming', 'college'],
        'pros': ['Pre-installed Ubuntu Linux', 'Strong value under ₹45k'],
        'cons': ['Basic integrated GPU', 'Plastic top lid'],
        'is_sample': True,
    },
    # 8 Smartphones
    {
        'id': 'pixelon-a1',
        'name': 'Pixelon A1',
        'brand': 'Pixelon',
        'category': 'phone',
        'price': 27999,
        'seller': 'Pixelon Direct (Sample)',
        'rating': 4.7,
        'review_count': 890,
        'processor': 'Snapdragon 7+ Gen 3',
        'ram': 12,
        'storage': '256GB UFS 4.0',
        'gpu': '50MP OIS Camera',
        'display': '6.7" 120Hz AMOLED',
        'battery': '5500 mAh',
        'battery_hours': 16,
        'warranty': '1 Year Manufacturer',
        'use_cases': ['photography', 'college', 'gaming'],
        'pros': ['50MP OIS low-light camera', 'Large 5500 mAh battery'],
        'cons': ['No wireless charging', 'No microSD slot'],
        'is_sample': True,
    },
    {
        'id': 'aurora-x5',
        'name': 'Aurora X5',
        'brand': 'Aurora',
        'category': 'phone',
        'price': 25999,
        'seller': 'Aurora Store (Sample)',
        'rating': 4.6,
        'review_count': 540,
        'processor': 'Dimensity 8300',
        'ram': 12,
        'storage': '256GB',
        'gpu': '64MP OIS Camera',
        'display': '6.67" 120Hz OLED',
        'battery': '5000 mAh',
        'battery_hours': 14,
        'warranty': '1 Year Manufacturer',
        'use_cases': ['gaming', 'photography'],
        'pros': ['Fast Dimensity 8300 GPU', '80W fast charging'],
        'cons': ['Pre-installed apps', 'Plastic frame'],
        'is_sample': True,
    },
    {
        'id': 'solis-cam-pro',
        'name': 'Solis Cam Pro',
        'brand': 'Solis',
        'category': 'phone',
        'price': 42999,
        'seller': 'Solis Mobile (Sample)',
        'rating': 4.8,
        'review_count': 312,
        'processor': 'Snapdragon 8s Gen 3',
        'ram': 16,
        'storage': '512GB',
        'gpu': '50MP 1-inch OIS',
        'display': '6.78" LTPO AMOLED',
        'battery': '5200 mAh',
        'battery_hours': 15,
        'warranty': '1 Year Manufacturer',
        'use_cases': ['photography', 'office'],
        'pros': ['Flagship 1-inch camera sensor', 'LTPO 1-120Hz display'],
        'cons': ['Above ₹30,000 budget', 'Noticeable camera bump'],
        'is_sample': True,
    },
    {
        'id': 'terra-5g-lite',
        'name': 'Terra 5G Lite',
        'brand': 'Terra',
        'category': 'phone',
        'price': 15999,
        'seller': 'Terra Retail (Sample)',
        'rating': 4.2,
        'review_count': 1120,
        'processor': 'Snapdragon 6 Gen 1',
        'ram': 8,
        'storage': '128GB',
        'gpu': '50MP Camera',
        'display': '6.5" 120Hz LCD',
        'battery': '5000 mAh',
        'battery_hours': 15,
        'warranty': '1 Year Manufacturer',
        'use_cases': ['college', 'office'],
        'pros': ['Affordable 5G phone', 'Clean stock Android'],
        'cons': ['LCD screen instead of OLED', '18W charging'],
        'is_sample': True,
    },
    {
        'id': 'beacon-m4',
        'name': 'Beacon M4',
        'brand': 'Beacon',
        'category': 'phone',
        'price': 21999,
        'seller': 'Beacon Store (Sample)',
        'rating': 4.4,
        'review_count': 465,
        'processor': 'Dimensity 7200',
        'ram': 8,
        'storage': '256GB',
        'gpu': '50MP OIS Camera',
        'display': '6.6" AMOLED',
        'battery': '5400 mAh',
        'battery_hours': 16,
        'warranty': '1 Year Manufacturer',
        'use_cases': ['college', 'photography', 'office'],
        'pros': ['IP67 water resistance', 'Balanced camera & battery'],
        'cons': ['Single speaker', 'Average 4K video'],
        'is_sample': True,
    },
    {
        'id': 'prism-ultra',
        'name': 'Prism Ultra',
        'brand': 'Prism',
        'category': 'phone',
        'price': 54999,
        'seller': 'Prism Flagship (Sample)',
        'rating': 4.9,
        'review_count': 210,
        'processor': 'Snapdragon 8 Gen 3',
        'ram': 16,
        'storage': '512GB',
        'gpu': '200MP OIS Camera',
        'display': '6.8" QHD+ AMOLED',
        'battery': '5500 mAh',
        'battery_hours': 15,
        'warranty': '2 Years Care+',
        'use_cases': ['gaming', 'photography'],
        'pros': ['Flagship gaming performance', '200MP telephoto sensor'],
        'cons': ['Expensive flagship tier', 'Large 6.8" body'],
        'is_sample': True,
    },
    {
        'id': 'drift-compact',
        'name': 'Drift Compact',
        'brand': 'Drift',
        'category': 'phone',
        'price': 28999,
        'seller': 'Drift Direct (Sample)',
        'rating': 4.5,
        'review_count': 305,
        'processor': 'Snapdragon 7 Gen 3',
        'ram': 8,
        'storage': '256GB',
        'gpu': '50MP OIS Camera',
        'display': '6.1" 120Hz OLED',
        'battery': '4700 mAh',
        'battery_hours': 13,
        'warranty': '1 Year Manufacturer',
        'use_cases': ['office', 'photography'],
        'pros': ['Pocket-friendly 6.1" size', 'Aluminum frame'],
        'cons': ['Smaller 4700 mAh battery', 'No telephoto lens'],
        'is_sample': True,
    },
    {
        'id': 'verve-max',
        'name': 'Verve Max',
        'brand': 'Verve',
        'category': 'phone',
        'price': 23499,
        'seller': 'Verve Store (Sample)',
        'rating': 4.5,
        'review_count': 678,
        'processor': 'Dimensity 7300',
        'ram': 12,
        'storage': '256GB',
        'gpu': '50MP Camera',
        'display': '6.75" 120Hz AMOLED',
        'battery': '6000 mAh',
        'battery_hours': 19,
        'warranty': '1 Year Manufacturer',
        'use_cases': ['college', 'gaming'],
        'pros': ['Massive 6000 mAh battery', '12GB RAM under ₹25,000'],
        'cons': ['8.6mm thickness', 'No OIS on camera'],
        'is_sample': True,
    },
]


class CompareRequest(BaseModel):
    product_ids: list[str] = Field(min_length=2, max_length=4)


class RecommendRequest(BaseModel):
    category: str = 'laptop'
    budget: int = 70000
    purpose: str = 'programming'


def compute_recommendations(category: str, budget: int, purpose: str) -> dict[str, Any]:
    pool = [p for p in PRODUCT_CATALOGUE if p['category'] == category] or PRODUCT_CATALOGUE
    within = [p for p in pool if p['price'] <= budget] or pool

    def score_overall(p: dict) -> float:
        purpose_bonus = 1.5 if purpose in p.get('use_cases', []) else 0.0
        # Penalize excessive price so most expensive is NOT chosen by default
        return (p['rating'] * 2.0) + (p['ram'] / 8.0) + purpose_bonus - (p['price'] / 90000.0)

    def score_perf(p: dict) -> float:
        return (p['ram'] * 2.0) + p['rating']

    best_overall = max(within, key=score_overall)
    best_budget = min(within, key=lambda p: p['price'])
    best_perf = max(within, key=score_perf)

    return {
        'label': 'Sample catalogue recommendations (not live prices)',
        'best_overall': {
            'id': best_overall['id'],
            'name': best_overall['name'],
            'price': best_overall['price'],
            'reason': f'Balanced rating ({best_overall["rating"]}/5) and {purpose} fit within ₹{budget:,}.',
            'trade_off': best_overall['cons'][0],
        },
        'best_budget': {
            'id': best_budget['id'],
            'name': best_budget['name'],
            'price': best_budget['price'],
            'reason': f'Lowest price at ₹{best_budget["price"]:,} with {best_budget["ram"]}GB RAM.',
            'trade_off': best_budget['cons'][0],
        },
        'best_performance': {
            'id': best_perf['id'],
            'name': best_perf['name'],
            'price': best_perf['price'],
            'reason': f'Top memory & processor pairing ({best_perf["ram"]}GB RAM, {best_perf["processor"]}).',
            'trade_off': best_perf['cons'][0],
        },
    }


def fetch_live_products(query: str, max_price: int | None = None) -> list[dict[str, Any]]:
    """Fetch real product results from DummyJSON public e-commerce API."""
    clean = (query or '').strip()
    if not clean:
        return []
    try:
        resp = httpx.get(
            'https://dummyjson.com/products/search',
            params={'q': clean, 'limit': 12},
            timeout=5.0,
        )
        if resp.status_code != 200:
            return []
        items = resp.json().get('products') or []
        mapped: list[dict[str, Any]] = []
        for item in items:
            usd_price = float(item.get('price') or 0)
            inr_price = round(usd_price * 85)
            if max_price is not None and inr_price > max_price:
                continue
            cat_raw = str(item.get('category') or '').lower()
            cat = 'phone' if 'phone' in cat_raw else ('laptop' if 'laptop' in cat_raw else 'electronics')
            mapped.append({
                'id': f"live-{item.get('id')}",
                'name': str(item.get('title') or 'Product'),
                'brand': str(item.get('brand') or 'Brand'),
                'category': cat,
                'price': inr_price,
                'seller': 'Live API (DummyJSON)',
                'rating': float(item.get('rating') or 4.0),
                'review_count': len(item.get('reviews') or []),
                'processor': str(item.get('description') or '')[:60],
                'ram': 8,
                'storage': 'Live spec',
                'battery': 'Standard',
                'battery_hours': 10,
                'image_url': item.get('thumbnail') or (item.get('images') or [None])[0],
                'use_cases': ['general'],
                'highlights': [str(t) for t in (item.get('tags') or [])[:3]],
                'is_live': True,
            })
        return mapped
    except Exception:
        return []


@router.get('/search')
def search_products(
    q: str = Query(default=''),
    category: str = Query(default='all'),
    max_price: int = Query(default=100000, ge=1000),
    brand: str = Query(default='all'),
    min_rating: float = Query(default=0.0, ge=0.0, le=5.0),
    use_case: str = Query(default='all'),
    sort_by: str = Query(default='price_asc'),
    _user: User = Depends(get_current_user),
):
    q_low = q.strip().lower()
    results = []
    for p in PRODUCT_CATALOGUE:
        if category != 'all' and p['category'] != category:
            continue
        if p['price'] > max_price:
            continue
        if brand != 'all' and p['brand'].lower() != brand.lower():
            continue
        if p['rating'] < min_rating:
            continue
        if use_case != 'all' and use_case not in p.get('use_cases', []):
            continue
        if q_low and q_low not in p['name'].lower() and q_low not in p['processor'].lower() and q_low not in p['brand'].lower():
            continue
        results.append(p)

    if sort_by == 'rating_desc':
        results.sort(key=lambda x: x['rating'], reverse=True)
    elif sort_by == 'battery_desc':
        results.sort(key=lambda x: x.get('battery_hours', 0), reverse=True)
    elif sort_by == 'price_desc':
        results.sort(key=lambda x: x['price'], reverse=True)
    else:
        results.sort(key=lambda x: x['price'])

    if q_low:
        live_hits = fetch_live_products(q_low, max_price=max_price)
        if live_hits:
            results = live_hits + results
            return {'label': 'Live e-commerce API + sample catalogue', 'products': results}

    return {'label': 'Sample catalogue data, not live prices', 'products': results}


@router.get('/{product_id}')
def get_product(product_id: str, _user: User = Depends(get_current_user)):
    found = next((p for p in PRODUCT_CATALOGUE if p['id'] == product_id), None)
    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found.')
    return {'product': found}


@router.post('/compare')
def compare_products(payload: CompareRequest, _user: User = Depends(get_current_user)):
    items = [p for p in PRODUCT_CATALOGUE if p['id'] in payload.product_ids]
    if len(items) < 2:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Select 2 to 4 valid products.')
    return {'label': 'Sample catalogue data, not live prices', 'products': items}


@router.post('/recommend')
def recommend_products(payload: RecommendRequest, _user: User = Depends(get_current_user)):
    return compute_recommendations(payload.category, payload.budget, payload.purpose)
