export function SearchFilters({ filters, onChange, brands = [] }) {
  if (!filters) return null
  const isPhone = filters.category === 'phone'

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
        <h3 style={{ fontSize: '0.95rem' }}>Search &amp; Filter Products</h3>
        <span className="badge badge-sample">Sample catalogue, not live prices</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 10 }}>
        <div>
          <label htmlFor="pf-query" style={{ fontSize: '0.76rem', fontWeight: 600, display: 'block' }}>Search</label>
          <input
            id="pf-query"
            type="text"
            placeholder="Name, brand, CPU..."
            value={filters.q || ''}
            onChange={(e) => onChange({ ...filters, q: e.target.value })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          />
        </div>

        <div>
          <label htmlFor="pf-category" style={{ fontSize: '0.76rem', fontWeight: 600, display: 'block' }}>Category</label>
          <select
            id="pf-category"
            value={filters.category}
            onChange={(e) => onChange({ ...filters, category: e.target.value })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            <option value="laptop">Laptops</option>
            <option value="phone">Smartphones</option>
            <option value="all">All Electronics</option>
          </select>
        </div>

        <div>
          <label htmlFor="pf-budget" style={{ fontSize: '0.76rem', fontWeight: 600, display: 'block' }}>
            Max Budget: ₹{Number(filters.maxPrice).toLocaleString('en-IN')}
          </label>
          <input
            id="pf-budget"
            type="range"
            min={isPhone ? 15000 : 35000}
            max={90000}
            step={2500}
            value={filters.maxPrice}
            onChange={(e) => onChange({ ...filters, maxPrice: Number(e.target.value) })}
            style={{ width: '100%', marginTop: 10, accentColor: 'var(--intent-accent)' }}
          />
        </div>

        <div>
          <label htmlFor="pf-brand" style={{ fontSize: '0.76rem', fontWeight: 600, display: 'block' }}>Brand</label>
          <select
            id="pf-brand"
            value={filters.brand}
            onChange={(e) => onChange({ ...filters, brand: e.target.value })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            <option value="all">All Brands</option>
            {brands.map((b) => <option key={b} value={b}>{b}</option>)}
          </select>
        </div>

        <div>
          <label htmlFor="pf-rating" style={{ fontSize: '0.76rem', fontWeight: 600, display: 'block' }}>Min Rating</label>
          <select
            id="pf-rating"
            value={filters.minRating}
            onChange={(e) => onChange({ ...filters, minRating: Number(e.target.value) })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            <option value={0}>Any Rating</option>
            <option value={4.3}>4.3★ &amp; above</option>
            <option value={4.6}>4.6★ &amp; above</option>
          </select>
        </div>

        <div>
          <label htmlFor="pf-sort" style={{ fontSize: '0.76rem', fontWeight: 600, display: 'block' }}>Sort By</label>
          <select
            id="pf-sort"
            value={filters.sortBy}
            onChange={(e) => onChange({ ...filters, sortBy: e.target.value })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="rating_desc">Rating: Highest</option>
            <option value="battery_desc">Battery: Longest</option>
          </select>
        </div>
      </div>
    </div>
  )
}
