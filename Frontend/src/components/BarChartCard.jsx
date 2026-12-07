import { BarChart3 } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

export function BarChartCard({ salesAnalytics }) {
  const data = salesAnalytics?.top_products || []

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <BarChart3 size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Top Products by Revenue</h3>
      </div>

      {data.length === 0 ? (
        <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>No product data matches the current filter.</p>
      ) : (
        <div style={{ width: '100%', height: 240 }}>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data} margin={{ top: 8, right: 16, left: 6, bottom: 18 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.2)" />
              <XAxis dataKey="product" stroke="#94A3B8" fontSize={11} interval={0} angle={-15} textAnchor="end" height={45} />
              <YAxis stroke="#94A3B8" fontSize={11} tickFormatter={(v) => `₹${Math.round(v / 1000)}k`} />
              <Tooltip
                contentStyle={{ background: '#0F172A', border: '1px solid #1E293B', borderRadius: 8, color: '#F8FAFC' }}
                formatter={(val) => `₹${Number(val).toLocaleString('en-IN')}`}
              />
              <Bar dataKey="revenue" name="Revenue" fill="#06B6D4" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}
