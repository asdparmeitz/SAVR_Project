import { Link } from 'react-router-dom'
import { useTokens } from '../hooks/useTokens'
import RiskBadge from '../components/RiskBadge'

function ScoreRing({ score }: { score: number | null }) {
  if (score === null) return <span className="text-gray-600 text-sm">—</span>
  const pct = Math.round(score * 100)
  const color = score < 0.3 ? 'text-green-400' : score < 0.6 ? 'text-yellow-400' : score < 0.8 ? 'text-orange-400' : 'text-red-400'
  return <span className={`text-2xl font-bold tabular-nums ${color}`}>{pct}</span>
}

export default function TokenListView() {
  const { data, isLoading, error } = useTokens()

  return (
    <main className="max-w-5xl mx-auto px-6 py-10">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-100">Token Risk Dashboard</h1>
        <p className="text-sm text-gray-500 mt-1">
          Structural risk analysis based on on-chain data — supply concentration, liquidity, and wallet behaviour.
        </p>
      </div>

      {isLoading && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="bg-gray-900 rounded-xl border border-gray-800 p-5 animate-pulse h-36" />
          ))}
        </div>
      )}

      {error && (
        <div className="bg-red-950 border border-red-800 rounded-xl p-6 text-red-300">
          <p className="font-medium">Could not load tokens</p>
          <p className="text-sm mt-1 text-red-400">Make sure the backend is running and ingestion has completed.</p>
        </div>
      )}

      {data && data.length === 0 && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-8 text-center">
          <p className="text-gray-400">No tokens ingested yet.</p>
          <p className="text-sm text-gray-600 mt-2">
            Run <code className="text-indigo-400">python scripts/run_ingestion.py</code> to populate data.
          </p>
        </div>
      )}

      {data && data.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {data.map((token) => (
            <Link
              key={token.address}
              to={`/tokens/${token.address}`}
              className="bg-gray-900 rounded-xl border border-gray-800 p-5 hover:border-indigo-700 transition-colors group"
            >
              <div className="flex items-start justify-between mb-3">
                <div>
                  <p className="text-lg font-bold text-gray-100 group-hover:text-indigo-300 transition-colors">
                    {token.symbol}
                  </p>
                  <p className="text-xs text-gray-500">{token.name}</p>
                </div>
                <RiskBadge level={token.risk_level} />
              </div>
              <div className="flex items-end justify-between">
                <div>
                  <p className="text-xs text-gray-600 mb-0.5">Risk Score</p>
                  <ScoreRing score={token.composite_score} />
                </div>
                <span className="text-xs text-indigo-500 group-hover:text-indigo-400">View Analysis →</span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </main>
  )
}
