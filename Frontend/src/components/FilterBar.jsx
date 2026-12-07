export function FilterBar({ data, filters, onChangeFilters }) {
  if (!data || !filters) return null
  const brands = data.brands || []
  const isPhone = data.category === 'phone'
  const useCases = isPhone
    ? ['all', 'photography', 'gaming', 'college', 'office']
    : ['all', 'programming', 'gaming', 'college', 'office']

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
        <h3 style={{ fontSize: '0.95rem' }}>Filter &amp; Sort {isPhone ? 'Smartphones' : 'Laptops'}</h3>
        <span className="badge badge-sample">{data.label || 'Sample data, not live prices'}</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 12 }}>
        <div>
          <label htmlFor="budget-slider" style={{ fontSize: '0.78rem', fontWeight: 600, display: 'block' }}>
            Max Budget: ₹{Number(filters.maxPrice).toLocaleString('en-IN')}
          </label>
          <input
            id="budget-slider"
            type="range"
            min={isPhone ? 15000 : 35000}
            max={isPhone ? 60000 : 85000}
            step={2500}
            value={filters.maxPrice}
            onChange={(e) => onChangeFilters({ ...filters, maxPrice: Number(e.target.value) })}
            style={{ width: '100%', marginTop: 8, accentColor: 'var(--intent-accent)' }}
          />
        </div>

        <div>
          <label htmlFor="brand-select" style={{ fontSize: '0.78rem', fontWeight: 600, display: 'block' }}>Brand</label>
          <select
            id="brand-select"
            value={filters.brand}
            onChange={(e) => onChangeFilters({ ...filters, brand: e.target.value })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            <option value="all">All Brands</option>
            {brands.map((b) => <option key={b} value={b}>{b}</option>)}
          </select>
        </div>

        <div>
          <label htmlFor="ram-select" style={{ fontSize: '0.78rem', fontWeight: 600, display: 'block' }}>Min RAM</label>
          <select
            id="ram-select"
            value={filters.minRam}
            onChange={(e) => onChangeFilters({ ...filters, minRam: Number(e.target.value) })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            <option value={8}>8GB+</option>
            <option value={12}>12GB+</option>
            <option value={16}>16GB+</option>
            <option value={32}>32GB+</option>
          </select>
        </div>

        <div>
          <label htmlFor="usecase-select" style={{ fontSize: '0.78rem', fontWeight: 600, display: 'block' }}>Use Case</label>
          <select
            id="usecase-select"
            value={filters.useCase}
            onChange={(e) => onChangeFilters({ ...filters, useCase: e.target.value })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            {useCases.map((u) => <option key={u} value={u}>{u === 'all' ? 'All Uses' : u}</option>)}
          </select>
        </div>

        <div>
          <label htmlFor="sort-select" style={{ fontSize: '0.78rem', fontWeight: 600, display: 'block' }}>Sort By</label>
          <select
            id="sort-select"
            value={filters.sortBy}
            onChange={(e) => onChangeFilters({ ...filters, sortBy: e.target.value })}
            style={{ width: '100%', minHeight: 44, marginTop: 4, borderRadius: 10, border: '1px solid var(--border-color)', padding: '6px 10px' }}
          >
            <option value="price_asc">Price: Low to High</option>
            <option value="rating_desc">Rating: Highest</option>
            <option value="battery_desc">Battery: Longest</option>
          </select>
        </div>
      </div>
    </div>
  )
}
