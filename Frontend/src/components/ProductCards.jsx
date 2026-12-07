import { CheckSquare, Square, Star } from 'lucide-react'
import { EmptyResultsState } from './EmptyResultsState'
import { ProductImage } from './ProductImage'

export function ProductCards({ products = [], selectedIds = [], onToggleCompare }) {
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
        <h3 style={{ fontSize: '0.95rem' }}>Products ({products.length}) — Select 2 to 4 to compare</h3>
        <span className="badge badge-sample">Sample data, not live prices</span>
      </div>

      {products.length === 0 ? (
        <EmptyResultsState
          title="No products found matching your requirements."
          suggestion="Try changing your budget, brand, or search terms."
        />
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(235px, 1fr))', gap: 14 }}>
          {products.map((p) => {
            const isSelected = selectedIds.includes(p.id)
            const disabled = !isSelected && selectedIds.length >= 4
            return (
              <div
                key={p.id}
                style={{
                  border: `1px solid ${isSelected ? 'var(--intent-accent)' : 'var(--border-color)'}`,
                  borderRadius: 14,
                  padding: 12,
                  background: '#FFFFFF',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  gap: 10,
                }}
              >
                <div>
                  <ProductImage product={p} />
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 10 }}>
                    <strong style={{ fontSize: '0.94rem' }}>{p.name}</strong>
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 3, fontSize: '0.76rem', fontWeight: 600 }}>
                      <Star size={13} color="#D97706" fill="#D97706" />
                      {p.rating} ({p.review_count})
                    </span>
                  </div>
                  <div style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--intent-accent)', marginTop: 4 }}>
                    ₹{p.price.toLocaleString('en-IN')}
                  </div>
                  <div style={{ fontSize: '0.74rem', color: 'var(--text-secondary)', marginTop: 2 }}>
                    Seller: {p.seller}
                  </div>
                  <div style={{ fontSize: '0.77rem', color: 'var(--text-secondary)', marginTop: 6 }}>
                    {p.processor} • {p.ram}GB • {p.storage} • {p.battery}
                  </div>
                </div>

                <button
                  type="button"
                  disabled={disabled}
                  onClick={() => onToggleCompare && onToggleCompare(p.id)}
                  className={`btn ${isSelected ? 'btn-primary' : ''}`}
                  style={{ width: '100%', opacity: disabled ? 0.5 : 1 }}
                >
                  {isSelected ? <CheckSquare size={15} /> : <Square size={15} />}
                  {isSelected ? 'Selected for Compare' : disabled ? 'Max 4 selected' : 'Compare'}
                </button>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
