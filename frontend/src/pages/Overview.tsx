import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { summary, sampleData } from '../api'
import { Card } from '../components/Card'

export default function Overview() {
  const [sum, setSum] = useState<Record<string, unknown> | null>(null)
  const [sample, setSample] = useState<Record<string, unknown>[]>([])
  const [err, setErr] = useState<string | null>(null)

  useEffect(() => {
    summary()
      .then((r) => setSum(r.data))
      .catch((e) => setErr(e.message))
    sampleData(15)
      .then((r) => setSample(r.data))
      .catch(() => {})
  }, [])

  if (err) return <div className="text-red-600 p-4">Error: {err}</div>

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-slate-900">Overview</h1>
        <p className="text-slate-600 mt-1">Data summary and sample records for airline market competition and airfare.</p>
      </div>
      {sum && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: 'Total route records', value: sum.total_route_records },
            { label: 'Unique routes', value: sum.unique_routes },
            { label: 'Unique carriers', value: sum.unique_carriers },
            { label: 'Average fare', value: sum.average_fare != null ? `$${Number(sum.average_fare).toFixed(2)}` : '–' },
            { label: 'Average passengers', value: sum.average_passengers != null ? Number(sum.average_passengers).toLocaleString() : '–' },
          ].map((item, i) => (
            <Card key={item.label} delay={i * 0.05}>
              <p className="text-sm text-slate-500">{item.label}</p>
              <p className="text-xl font-semibold text-slate-900 mt-1">{String(item.value)}</p>
            </Card>
          ))}
        </div>
      )}
      <Card>
        <h2 className="text-lg font-semibold mb-3">Sample data</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-200">
                {sample[0] && Object.keys(sample[0]).slice(0, 8).map((k) => (
                  <th key={k} className="text-left py-2 px-2 font-medium text-slate-600">{k}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {sample.slice(0, 10).map((row, i) => (
                <tr key={i} className="border-b border-slate-100">
                  {row && Object.values(row).slice(0, 8).map((v, j) => (
                    <td key={j} className="py-2 px-2">{String(v)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </motion.div>
  )
}
