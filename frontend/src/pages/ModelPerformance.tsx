import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { modelPerformance, featureImportance } from '../api'
import { Card } from '../components/Card'

export default function ModelPerformance() {
  const [perf, setPerf] = useState<{ performance?: { model: string; rmse: number; mae: number; r2: number }[]; best_model?: string } | null>(null)
  const [fi, setFi] = useState<{ feature: string; importance: number }[]>([])
  const [err, setErr] = useState<string | null>(null)

  useEffect(() => {
    modelPerformance()
      .then((r) => setPerf(r.data as { performance?: { model: string; rmse: number; mae: number; r2: number }[]; best_model?: string }))
      .catch((e) => setErr(e.message))
    featureImportance()
      .then((r) => setFi(Array.isArray(r.data) ? r.data : []))
      .catch(() => {})
  }, [])

  if (err) return <div className="text-red-600 p-4">Error: {err}</div>

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-slate-900">Model Performance</h1>
        <p className="text-slate-600 mt-1">Compare Linear Regression, Random Forest, Gradient Boosting, and XGBoost.</p>
      </div>
      {perf?.best_model && (
        <Card>
          <p className="text-sm text-slate-500">Best model (by R²)</p>
          <p className="text-2xl font-bold text-primary-600">{perf.best_model}</p>
        </Card>
      )}
      {perf?.performance && perf.performance.length > 0 && (
        <>
          <Card>
            <h2 className="text-lg font-semibold mb-4">Metrics by model</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-200">
                    <th className="text-left py-2 font-medium">Model</th>
                    <th className="text-right py-2 font-medium">RMSE</th>
                    <th className="text-right py-2 font-medium">MAE</th>
                    <th className="text-right py-2 font-medium">R²</th>
                  </tr>
                </thead>
                <tbody>
                  {perf.performance.map((p) => (
                    <tr key={p.model} className="border-b border-slate-100">
                      <td className="py-2 font-medium">{p.model}</td>
                      <td className="text-right">{p.rmse.toFixed(4)}</td>
                      <td className="text-right">{p.mae.toFixed(4)}</td>
                      <td className="text-right">{p.r2.toFixed(4)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
          <div className="grid md:grid-cols-2 gap-6">
            <Card>
              <h3 className="font-semibold text-slate-800 mb-4">R² by model</h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={perf.performance}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="model" tick={{ fontSize: 11 }} />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="r2" fill="#3b82f6" name="R²" radius={4} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>
            <Card>
              <h3 className="font-semibold text-slate-800 mb-4">Feature importance (best model)</h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={fi.slice(0, 12)} layout="vertical" margin={{ left: 80 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" />
                    <YAxis type="category" dataKey="feature" width={75} tick={{ fontSize: 10 }} />
                    <Tooltip />
                    <Bar dataKey="importance" fill="#6366f1" name="Importance" radius={2} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>
          </div>
        </>
      )}
    </motion.div>
  )
}
