import { PieChart as PieIcon } from 'lucide-react'
import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'

const PIE_COLORS = ['#06B6D4', '#3B82F6', '#10B981', '#F59E0B', '#A855F7', '#EC4899']

export function PieChartCard({ salesAnalytics }) {
  const data = salesAnalytics?.category_share || []

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <PieIcon size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Category Revenue Share</h3>
      </div>

      {data.length === 0 ? (
        <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>No category breakdown available.</p>
      ) : (
        <div style={{ width: '100%', height: 230 }}>
          <ResponsiveContainer width="100%" height={230}>
            <PieChart>
              <Pie
                data={data}
                dataKey="revenue"
                nameKey="category"
                cx="50%"
                cy="48%"
                innerRadius={48}
                outerRadius={78}
                paddingAngle={3}
              >
                {data.map((entry, idx) => (
                  <Cell key={entry.category} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ background: '#0F172A', border: '1px solid #1E293B', borderRadius: 8, color: '#F8FAFC' }}
                formatter={(val, name, item) => [`₹${Number(val).toLocaleString('en-IN')} (${item?.payload?.share_pct || 0}%)`, name]}
              />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}
