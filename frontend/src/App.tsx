import { Routes, Route, NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import Overview from './pages/Overview'
import CompetitionAnalysis from './pages/CompetitionAnalysis'
import RegressionInsights from './pages/RegressionInsights'
import MLPrediction from './pages/MLPrediction'
import ModelPerformance from './pages/ModelPerformance'

const nav = [
  { to: '/', label: 'Overview' },
  { to: '/competition', label: 'Competition Analysis' },
  { to: '/regression', label: 'Regression Insights' },
  { to: '/predict', label: 'ML Prediction' },
  { to: '/model-performance', label: 'Model Performance' },
]

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-slate-900 text-white shadow-lg sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <motion.span className="text-xl font-bold" initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.3 }}>
            ✈️ Airfare & Competition
          </motion.span>
          <nav className="flex gap-1">
            {nav.map(({ to, label }, i) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  `px-3 py-2 rounded-lg text-sm font-medium transition-colors ${isActive ? 'bg-primary-500 text-white' : 'text-slate-300 hover:bg-slate-700 hover:text-white'}`
                }
              >
                {label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 py-6">
        <Routes>
          <Route path="/" element={<Overview />} />
          <Route path="/competition" element={<CompetitionAnalysis />} />
          <Route path="/regression" element={<RegressionInsights />} />
          <Route path="/predict" element={<MLPrediction />} />
          <Route path="/model-performance" element={<ModelPerformance />} />
        </Routes>
      </main>
    </div>
  )
}
