const COLORS: Record<string, string> = {
  low: 'bg-green-900 text-green-300 border-green-700',
  medium: 'bg-yellow-900 text-yellow-300 border-yellow-700',
  high: 'bg-orange-900 text-orange-300 border-orange-700',
  critical: 'bg-red-900 text-red-300 border-red-700',
}

export default function RiskBadge({ level }: { level: string | null }) {
  const cls = COLORS[level ?? ''] ?? 'bg-gray-800 text-gray-400 border-gray-700'
  return (
    <span className={`inline-block px-2 py-0.5 text-xs font-semibold rounded border ${cls} uppercase tracking-wide`}>
      {level ?? 'unknown'}
    </span>
  )
}
