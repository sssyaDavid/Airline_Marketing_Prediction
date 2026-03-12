import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, ScatterChart, Scatter, LineChart, Line, CartesianGrid, Legend,
} from 'recharts'
import {
  competitionSummary,
  fareByCarriers,
  hhiVsFare,
  fareByHhiBucket,
  trends,
  topRoutes,
  competitionLevelDist,
  insights,
} from '../api'
import { Card } from '../components/Card'

export default function CompetitionAnalysis() {
  const [summary, setSummary] = useState<Record<string, unknown> | null>(null)
  const [byCarriers, setByCarriers] = useState<{ number_of_carriers: number; average_fare: number }[]>([])
  const [hhiScatter, setHhiScatter] = useState<{ hhi: number; average_fare: number; route?: string }[]>([])
  const [hhiBucket, setHhiBucket] = useState<{ hhi_bucket: string; average_fare: number }[]>([])
  const [trendsData, setTrendsData] = useState<{ period: string; average_fare: number; hhi?: number; number_of_carriers?: number }[]>([])
  const [expensive, setExpensive] = useState<Record<string, unknown>[]>([])
  const [busiest, setBusiest] = useState<Record<string, unknown>[]>([])
  const [levelDist, setLevelDist] = useState<{ competition_level: string; count: number }[]>([])
  const [insightList, setInsightList] = useState<string[]>([])
  const [err, setErr] = useState<string | null>(null)

  useEffect(() => {
    const load = async () => {
      try {
        const [s, c, h, b, t, ex, bu, l, i] = await Promise.all([
          competitionSummary().then((r) => r.data),
          fareByCarriers().then((r) => r.data),
          hhiVsFare(1500).then((r) => r.data),
          fareByHhiBucket(5).then((r) => r.data),
          trends().then((r) => r.data),
          topRoutes('expensive', 10).then((r) => r.data),
          topRoutes('busiest', 10).then((r) => r.data),
          competitionLevelDist().then((r) => r.data),
          insights().then((r) => r.data),
        ])
        setSummary(s as Record<string, unknown>)
        setByCarriers((c as { number_of_carriers: number; average_fare: number }[]) || [])
        setHhiScatter((h as { hhi: number; average_fare: number }[]) || [])
        setHhiBucket((b as { hhi_bucket: string; average_fare: number }[]) || [])
        setTrendsData((t as { period: string; average_fare: number; hhi?: number }[]) || [])
        setExpensive((ex as Record<string, unknown>[]) || [])
        setBusiest((bu as Record<string, unknown>[]) || [])
        setLevelDist((l as { competition_level: string; count: number }[]) || [])
        setInsightList((i as string[]) || [])
      } catch (e: unknown) {
        setErr(e instanceof Error ? e.message : 'Failed to load')
      }
    }
    load()
  }, [])

  if (err) return <div className="text-red-600 p-4">Error: {err}</div>

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8">
      <div className="rounded-2xl bg-gradient-to-br from-indigo-600 to-blue-800 text-white p-8 shadow-xl">
        <h1 className="text-3xl font-bold">Competition Analysis</h1>
        <p className="text-indigo-100 mt-2 text-lg">Analyze how airline concentration, carrier count, and market structure influence ticket prices.</p>
        <p className="text-indigo-200 mt-1">Route-level HHI, number of carriers, and fare relationships.</p>
      </div>

      {summary && (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          {[
            { label: 'Average Fare', value: `$${Number(summary.average_fare || 0).toFixed(2)}` },
            { label: 'Average HHI', value: summary.average_hhi != null ? Number(summary.average_hhi).toFixed(3) : '–' },
            { label: 'Avg # Carriers', value: summary.average_number_of_carriers != null ? Number(summary.average_number_of_carriers).toFixed(1) : '–' },
            { label: 'Avg Fare (High Conc.)', value: summary.avg_fare_high_concentration != null ? `$${Number(summary.avg_fare_high_concentration).toFixed(2)}` : '–' },
            { label: 'Avg Fare (Low Conc.)', value: summary.avg_fare_low_concentration != null ? `$${Number(summary.avg_fare_low_concentration).toFixed(2)}` : '–' },
            { label: '% Highly Competitive', value: summary.pct_highly_competitive != null ? `${Number(summary.pct_highly_competitive).toFixed(1)}%` : '–' },
          ].map((item, i) => (
            <Card key={item.label} delay={i * 0.04}>
              <p className="text-sm text-slate-500">{item.label}</p>
              <p className="text-xl font-semibold text-slate-900 mt-1">{item.value}</p>
            </Card>
          ))}
        </div>
      )}

      <div className="grid md:grid-cols-2 gap-6">
        <Card>
          <h3 className="font-semibold text-slate-800 mb-4">Average Fare by Number of Carriers</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={byCarriers}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="number_of_carriers" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="average_fare" fill="#3b82f6" name="Avg Fare" radius={4} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
        <Card>
          <h3 className="font-semibold text-slate-800 mb-4">Average Fare by HHI Bucket</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={hhiBucket} margin={{ left: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="hhi_bucket" tick={{ fontSize: 10 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="average_fare" fill="#6366f1" name="Avg Fare" radius={4} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      <Card>
        <h3 className="font-semibold text-slate-800 mb-4">HHI vs Fare (sample)</h3>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="hhi" name="HHI" />
              <YAxis dataKey="average_fare" name="Fare" />
              <Tooltip cursor={{ strokeDasharray: '3 3' }} />
              <Scatter data={hhiScatter} fill="#2563eb" fillOpacity={0.6} name="Route" />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      </Card>

      <Card>
        <h3 className="font-semibold text-slate-800 mb-4">Quarterly Trend: Fare & Competition</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={trendsData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip />
              <Legend />
              <Line yAxisId="left" type="monotone" dataKey="average_fare" stroke="#2563eb" name="Avg Fare" strokeWidth={2} dot={{ r: 3 }} />
              {trendsData[0] && 'hhi' in trendsData[0] && <Line yAxisId="right" type="monotone" dataKey="hhi" stroke="#10b981" name="HHI" strokeWidth={2} dot={{ r: 3 }} />}
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Card>

      <div className="grid md:grid-cols-3 gap-6">
        <Card>
          <h3 className="font-semibold text-slate-800 mb-3">Top 10 Most Expensive Routes</h3>
          <ul className="space-y-2 text-sm">
            {expensive.slice(0, 10).map((r, i) => (
              <li key={i} className="flex justify-between">
                <span className="truncate max-w-[180px]" title={String(r.route)}>{String(r.route)}</span>
                <span className="font-medium">${Number(r.average_fare || 0).toFixed(0)}</span>
              </li>
            ))}
          </ul>
        </Card>
        <Card>
          <h3 className="font-semibold text-slate-800 mb-3">Top 10 Busiest Routes</h3>
          <ul className="space-y-2 text-sm">
            {busiest.slice(0, 10).map((r, i) => (
              <li key={i} className="flex justify-between">
                <span className="truncate max-w-[180px]" title={String(r.route)}>{String(r.route)}</span>
                <span className="font-medium">{Number(r.total_route_passengers || 0).toLocaleString()}</span>
              </li>
            ))}
          </ul>
        </Card>
        <Card>
          <h3 className="font-semibold text-slate-800 mb-3">Competition Level Distribution</h3>
          <div className="h-40 flex items-end gap-2">
            {levelDist.map((d, i) => (
              <div key={d.competition_level} className="flex-1 flex flex-col items-center">
                <div className="w-full bg-primary-500 rounded-t" style={{ height: `${(d.count / Math.max(...levelDist.map((x) => x.count))) * 120}px` }} />
                <span className="text-xs mt-1">{d.competition_level}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {insightList.length > 0 && (
        <div>
          <h2 className="text-xl font-bold text-slate-900 mb-4">Insights & Interpretation</h2>
          <div className="grid md:grid-cols-2 gap-4">
            {insightList.map((text, i) => (
              <Card key={i} delay={i * 0.05}>
                <p className="text-slate-700">{text}</p>
              </Card>
            ))}
          </div>
        </div>
      )}
    </motion.div>
  )
}
