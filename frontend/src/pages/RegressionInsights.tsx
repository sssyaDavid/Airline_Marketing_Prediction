import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { regressionResults } from '../api'
import { Card } from '../components/Card'

export default function RegressionInsights() {
  const [res, setRes] = useState<{
    r_squared?: number
    adj_r_squared?: number
    coefficients?: { variable: string; coefficient: number; pvalue: number; conf_low: number; conf_high: number }[]
  } | null>(null)
  const [err, setErr] = useState<string | null>(null)

  useEffect(() => {
    regressionResults()
      .then((r) => setRes(r.data))
      .catch((e) => setErr(e.message))
  }, [])

  if (err) return <div className="text-red-600 p-4">Error: {err}</div>

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-slate-900">Regression Insights</h1>
        <p className="text-slate-600 mt-1">OLS regression: fare ~ HHI, number of carriers, distance, passengers, quarter, year.</p>
      </div>
      {res && (
        <>
          <div className="flex gap-4">
            <Card>
              <p className="text-sm text-slate-500">R²</p>
              <p className="text-2xl font-bold text-primary-600">{res.r_squared != null ? res.r_squared.toFixed(4) : '–'}</p>
            </Card>
            <Card>
              <p className="text-sm text-slate-500">Adjusted R²</p>
              <p className="text-2xl font-bold text-primary-600">{res.adj_r_squared != null ? res.adj_r_squared.toFixed(4) : '–'}</p>
            </Card>
          </div>
          <Card>
            <h2 className="text-lg font-semibold mb-3">Coefficients</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-200">
                    <th className="text-left py-2 font-medium">Variable</th>
                    <th className="text-right py-2 font-medium">Coefficient</th>
                    <th className="text-right py-2 font-medium">p-value</th>
                    <th className="text-right py-2 font-medium">CI low</th>
                    <th className="text-right py-2 font-medium">CI high</th>
                  </tr>
                </thead>
                <tbody>
                  {res.coefficients?.map((c) => (
                    <tr key={c.variable} className={`border-b border-slate-100 ${c.pvalue < 0.05 ? 'bg-blue-50/50' : ''}`}>
                      <td className="py-2 font-medium">{c.variable}</td>
                      <td className="text-right">{c.coefficient.toFixed(4)}</td>
                      <td className={`text-right ${c.pvalue < 0.05 ? 'text-green-600 font-medium' : ''}`}>{c.pvalue.toFixed(4)}</td>
                      <td className="text-right text-slate-600">{c.conf_low.toFixed(4)}</td>
                      <td className="text-right text-slate-600">{c.conf_high.toFixed(4)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-slate-500 text-sm mt-3">Rows with p-value &lt; 0.05 are highlighted as statistically significant.</p>
          </Card>
        </>
      )}
    </motion.div>
  )
}
