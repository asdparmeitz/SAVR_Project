import { useParams, Link } from 'react-router-dom'
import { useRiskProfile } from '../hooks/useTokens'
import RiskBadge from '../components/RiskBadge'
import RiskGauge from '../components/RiskGauge'
import AIExplanationCard from '../components/AIExplanationCard'
import GraphVisualization from '../components/GraphVisualization'
import MetricsBreakdown from '../components/MetricsBreakdown'

export default function TokenDetailView() {
  const { address } = useParams<{ address: string }>()
  const { data: profile, isLoading, error } = useRiskProfile(address ?? '')

  if (isLoading) {
    return (
      <main className="max-w-6xl mx-auto px-6 py-10 space-y-4">
        <div className="h-8 w-48 bg-gray-800 rounded animate-pulse" />
        <div className="grid grid-cols-2 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-64 bg-gray-900 rounded-xl animate-pulse" />
          ))}
        </div>
      </main>
    )
  }

  if (error || !profile) {
    return (
      <main className="max-w-6xl mx-auto px-6 py-10">
        <Link to="/tokens" className="text-indigo-400 text-sm hover:underline">← Back</Link>
        <div className="mt-6 bg-red-950 border border-red-800 rounded-xl p-6 text-red-300">
          <p className="font-medium">Token not found or not yet ingested.</p>
          <p className="text-sm mt-1 text-red-400">{address}</p>
        </div>
      </main>
    )
  }

  return (
    <main className="max-w-6xl mx-auto px-6 py-10 space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <Link to="/tokens" className="text-indigo-400 text-sm hover:underline">← All Tokens</Link>
          <h1 className="text-2xl font-bold text-gray-100 mt-2">
            {profile.token_symbol}
            <span className="ml-2 text-gray-500 font-normal text-lg">{profile.token_name}</span>
          </h1>
          <p className="text-xs text-gray-600 mt-1 font-mono">{profile.token_address}</p>
        </div>
        <div className="text-right">
          <RiskBadge level={profile.risk_level} />
          <p className="text-xs text-gray-600 mt-1">
            Updated {new Date(profile.analysis_timestamp).toLocaleString()}
          </p>
        </div>
      </div>

      {/* Gauges row */}
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-6">
        <h2 className="text-base font-semibold text-gray-100 mb-4">Risk Scores</h2>
        <div className="flex flex-wrap justify-around gap-4">
          <div className="flex flex-col items-center">
            <RiskGauge label="Whale" score={profile.whale_score} />
          </div>
          <div className="flex flex-col items-center">
            <RiskGauge label="Liquidity" score={profile.liquidity_score} />
          </div>
          <div className="flex flex-col items-center">
            <RiskGauge label="Exchange" score={profile.exchange_score} />
          </div>
          <div className="flex flex-col items-center">
            <RiskGauge label="Clustering" score={profile.clustering_score} />
          </div>
          <div className="flex flex-col items-center">
            <RiskGauge label="Composite" score={profile.composite_score} size={140} />
          </div>
        </div>
      </div>

      {/* AI + Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <AIExplanationCard address={profile.token_address} />
        <MetricsBreakdown profile={profile} />
      </div>

      {/* Graph */}
      <GraphVisualization address={profile.token_address} />
    </main>
  )
}
