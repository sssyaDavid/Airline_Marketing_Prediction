import { motion } from 'framer-motion'

export function Card({
  children,
  className = '',
  delay = 0,
}: {
  children: React.ReactNode
  className?: string
  delay?: number
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay }}
      className={`rounded-xl border border-slate-200 bg-white shadow-sm p-4 ${className}`}
    >
      {children}
    </motion.div>
  )
}
