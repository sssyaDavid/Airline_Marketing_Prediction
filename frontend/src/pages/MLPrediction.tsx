import { useState } from 'react'
import { motion } from 'framer-motion'
import { predict } from '../api'
import { Card } from '../components/Card'

export default function MLPrediction() {
  const [year, setYear] = useState('2022')
  const [quarter, setQuarter] = useState('2')
  const [route_distance, setRouteDistance] = useState('500')
  const [passengers, setPassengers] = useState('10000')
  const [number_of_carriers, setNumberCarriers] = useState('2')
  const [hhi, setHhi] = useState('0.5')
  const [origin_cur_fare, setOriginFare] = useState('200')
  const [dest_cur_fare, setDestFare] = useState('180')
  const [result, setResult] = useState<{ predicted_fare?: number; model_used?: string; input_echo?: Record<string, unknown> } | null>(null)
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState<string | null>(null)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setErr(null)
    setResult(null)
    setLoading(true)
    predict({
      year: Number(year),
      quarter: Number(quarter),
      route_distance: Number(route_distance),
      passengers: Number(passengers),
      number_of_carriers: Number(number_of_carriers),
      hhi: Number(hhi),
      origin_cur_fare: Number(origin_cur_fare),
      dest_cur_fare: Number(dest_cur_fare),
    })
      .then((r) => setResult(r.data as { predicted_fare?: number; model_used?: string; input_echo?: Record<string, unknown> }))
      .catch((e) => setErr(e.response?.data?.detail || e.message))
      .finally(() => setLoading(false))
  }

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-slate-900">ML Prediction</h1>
        <p className="text-slate-600 mt-1">Predict average fare for a route using the trained model. Missing fields are filled with median values.</p>
      </div>
      <div className="grid md:grid-cols-2 gap-6">
        <Card>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700">Year</label>
                <input type="number" value={year} onChange={(e) => setYear(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Quarter</label>
                <input type="number" min="1" max="4" value={quarter} onChange={(e) => setQuarter(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Route distance (mi)</label>
                <input type="number" value={route_distance} onChange={(e) => setRouteDistance(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Passengers</label>
                <input type="number" value={passengers} onChange={(e) => setPassengers(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700"># Carriers</label>
                <input type="number" value={number_of_carriers} onChange={(e) => setNumberCarriers(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">HHI</label>
                <input type="number" step="0.01" value={hhi} onChange={(e) => setHhi(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Origin avg fare</label>
                <input type="number" value={origin_cur_fare} onChange={(e) => setOriginFare(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Dest avg fare</label>
                <input type="number" value={dest_cur_fare} onChange={(e) => setDestFare(e.target.value)} className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
            </div>
            <button type="submit" disabled={loading} className="w-full rounded-lg bg-primary-600 text-white py-2 font-medium hover:bg-primary-700 disabled:opacity-50">
              {loading ? 'Predicting…' : 'Predict Fare'}
            </button>
          </form>
        </Card>
        <Card>
          <h3 className="font-semibold text-slate-800 mb-3">Prediction result</h3>
          {err && <p className="text-red-600 text-sm">{err}</p>}
          {result && (
            <>
              <p className="text-3xl font-bold text-primary-600">${result.predicted_fare?.toFixed(2) ?? '–'}</p>
              <p className="text-sm text-slate-500 mt-1">Model: {result.model_used ?? '–'}</p>
              <p className="text-slate-600 text-sm mt-3">Inputs used (or imputed):</p>
              <pre className="mt-1 text-xs bg-slate-100 p-2 rounded overflow-auto max-h-48">{JSON.stringify(result.input_echo, null, 2)}</pre>
            </>
          )}
        </Card>
      </div>
    </motion.div>
  )
}
