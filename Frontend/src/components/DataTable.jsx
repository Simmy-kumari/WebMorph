import { useState } from 'react'
import { ArrowUpDown, Table as TableIcon } from 'lucide-react'

export function DataTable({ salesAnalytics, salesFilters, onFilterSales }) {
  const [sortField, setSortField] = useState('date')
  const [sortDir, setSortDir] = useState('asc')

  if (!salesAnalytics) return null

  const rows = [...(salesAnalytics.table_rows || [])]
  const options = salesAnalytics.filter_options || { months: [], categories: [], regions: [] }
  const filters = salesFilters || { month: 'all', category: 'all', region: 'all', search: '' }

  rows.sort((a, b) => {
    const av = a[sortField]
    const bv = b[sortField]
    if (typeof av === 'number' && typeof bv === 'number') {
      return sortDir === 'asc' ? av - bv : bv - av
    }
    return sortDir === 'asc'
      ? String(av || '').localeCompare(String(bv || ''))
      : String(bv || '').localeCompare(String(av || ''))
  })

  const toggleSort = (field) => {
    if (sortField === field) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortField(field)
      setSortDir('desc')
    }
  }

  const updateFilter = (patch) => {
    if (onFilterSales) {
      onFilterSales({ ...filters, ...patch })
    }
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <TableIcon size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Sales Dataset ({salesAnalytics.total_rows || rows.length} rows)</h3>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          <select
            aria-label="Filter by month"
            className="input"
            style={{ width: 'auto', minWidth: 115, padding: '6px 10px' }}
            value={filters.month}
            onChange={(e) => updateFilter({ month: e.target.value })}
          >
            <option value="all">All Months</option>
            {options.months.map((m) => (
              <option key={m} value={m}>{m}</option>
            ))}
          </select>

          <select
            aria-label="Filter by category"
            className="input"
            style={{ width: 'auto', minWidth: 125, padding: '6px 10px' }}
            value={filters.category}
            onChange={(e) => updateFilter({ category: e.target.value })}
          >
            <option value="all">All Categories</option>
            {options.categories.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>

          <select
            aria-label="Filter by region"
            className="input"
            style={{ width: 'auto', minWidth: 115, padding: '6px 10px' }}
            value={filters.region}
            onChange={(e) => updateFilter({ region: e.target.value })}
          >
            <option value="all">All Regions</option>
            {options.regions.map((r) => (
              <option key={r} value={r}>{r}</option>
            ))}
          </select>

          <input
            aria-label="Search sales rows"
            className="input"
            style={{ width: 150, padding: '6px 10px' }}
            placeholder="Search product..."
            value={filters.search}
            onChange={(e) => updateFilter({ search: e.target.value })}
          />
        </div>
      </div>

      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.82rem' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-secondary)' }}>
              {[
                ['date', 'Date'],
                ['product', 'Product'],
                ['category', 'Category'],
                ['region', 'Region'],
                ['units_sold', 'Units'],
                ['revenue', 'Revenue'],
                ['profit', 'Profit'],
              ].map(([key, label]) => (
                <th key={key} style={{ padding: '8px 10px', cursor: 'pointer', whiteSpace: 'nowrap' }} onClick={() => toggleSort(key)}>
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                    {label}
                    <ArrowUpDown size={12} />
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, idx) => (
              <tr key={`${row.date}-${row.product}-${idx}`} style={{ borderBottom: '1px solid var(--border-color)' }}>
                <td style={{ padding: '8px 10px', whiteSpace: 'nowrap' }}>{row.date}</td>
                <td style={{ padding: '8px 10px', fontWeight: 600 }}>{row.product}</td>
                <td style={{ padding: '8px 10px' }}>{row.category}</td>
                <td style={{ padding: '8px 10px' }}>{row.region}</td>
                <td style={{ padding: '8px 10px' }}>{row.units_sold}</td>
                <td style={{ padding: '8px 10px', fontWeight: 600 }}>₹{Number(row.revenue).toLocaleString('en-IN')}</td>
                <td style={{ padding: '8px 10px', color: '#10B981' }}>₹{Number(row.profit).toLocaleString('en-IN')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
