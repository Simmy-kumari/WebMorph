import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'

const COLORS = ['#4F46E5', '#7C3AED', '#059669', '#D97706', '#0284C7']

export function PieChartWidget({ data }) {
  const items = data?.items || []
  const dataKey = data?.dataKey || 'revenue'
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <h3 style={{ fontSize: '0.95rem' }}>{data?.label || 'Share'}</h3>
        <span className="badge badge-sample">Sample / CSV data</span>
      </div>
      <div style={{ width: '100%', height: 220 }}>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={items} dataKey={dataKey} nameKey="name" outerRadius={78} label>
              {items.map((entry, idx) => (
                <Cell key={entry.name || idx} fill={COLORS[idx % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
