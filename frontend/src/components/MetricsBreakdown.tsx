import { useState } from 'react'
import type { TokenRiskProfile } from '../api/client'

interface Props {
  profile: TokenRiskProfile
}

type Tab = 'whale' | 'liquidity' | 'exchange' | 'clustering'

function ScoreBar({ score }: { score: number }) {
  const pct = Math.round(score * 100)
  const color = score < 0.3 ? 'bg-green-500' : score < 0.6 ? 'bg-yellow-500' : score < 0.8 ? 'bg-orange-500' : 'bg-red-500'
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 bg-gray-800 rounded-full h-2">
        <div className={`${color} h-2 rounded-full transition-all`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs text-gray-400 w-8 text-right">{pct}</span>
    </div>
  )
}

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex justify-between py-1.5 border-b border-gray-800 last:border-0 text-sm">
      <span className="text-gray-400">{label}</span>
      <span className="text-gray-100 font-medium">{value}</span>
    </div>
  )
}

function WhaleTab({ profile }: Props) {
  return (
    <div className="space-y-4">
      <ScoreBar score={profile.whale_score} />
      <div>
        <Row label="Top wallets supply share" value={`${profile.whale_share_pct.toFixed(1)}%`} />
        <Row label="HHI" value={profile.hhi.toFixed(6)} />
        <Row label="Holders tracked" value={profile.holder_count.toLocaleString()} />
      </div>
      {profile.top_whales.length > 0 && (
        <div>
          <p className="text-xs text-gray-500 mb-2 uppercase tracking-wide">Top Wallets</p>
          <div className="space-y-1">
            {profile.top_whales.map((w) => (
              <div key={w.address} className="flex justify-between text-xs py-1">
                <span className="text-gray-400 font-mono">{w.label || `${w.address.slice(0, 10)}…`}</span>
                <span className={w.pct_of_supply > 5 ? 'text-red-400' : 'text-gray-300'}>
                  {w.pct_of_supply.toFixed(2)}%
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function LiquidityTab({ profile }: Props) {
  return (
    <div className="space-y-4">
      <ScoreBar score={profile.liquidity_score} />
      <div>
        <Row label="Total DEX TVL" value={`$${profile.total_tvl_usd.toLocaleString(undefined, { maximumFractionDigits: 0 })}`} />
        <Row label="Pool count" value={profile.pool_count} />
        <Row label="Pool HHI" value={profile.pool_hhi.toFixed(4)} />
        <Row label="Top LP share" value={`${profile.top_lp_share_pct.toFixed(1)}%`} />
      </div>
      {profile.pools.length > 0 && (
        <div>
          <p className="text-xs text-gray-500 mb-2 uppercase tracking-wide">Top Pools</p>
          <div className="space-y-1">
            {profile.pools.map((p) => (
              <div key={p.address} className="flex justify-between text-xs py-1">
                <span className="text-gray-400">{p.exchange_name} {p.fee_tier ? `(${p.fee_tier / 10000}%)` : ''}</span>
                <span className="text-gray-300">${p.tvl_usd.toLocaleString(undefined, { maximumFractionDigits: 0 })}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function ExchangeTab({ profile }: Props) {
  return (
    <div className="space-y-4">
      <ScoreBar score={profile.exchange_score} />
      <div>
        <Row label="Top exchange" value={profile.top_exchange_name ?? 'N/A'} />
        <Row label="Top exchange TVL share" value={`${profile.top_exchange_tvl_share_pct.toFixed(1)}%`} />
        <Row label="CEX holder %" value={`${profile.cex_holder_pct.toFixed(1)}%`} />
      </div>
    </div>
  )
}

function ClusteringTab({ profile }: Props) {
  return (
    <div className="space-y-4">
      <ScoreBar score={profile.clustering_score} />
      <div>
        <Row label="Suspicious clusters" value={profile.suspicious_cluster_count} />
        <Row label="Largest cluster supply" value={`${profile.top_cluster_supply_pct.toFixed(1)}%`} />
      </div>
      {profile.notable_clusters.length > 0 && (
        <div>
          <p className="text-xs text-gray-500 mb-2 uppercase tracking-wide">Notable Clusters</p>
          {profile.notable_clusters.map((c) => (
            <div key={c.cluster_id} className="flex justify-between text-xs py-1">
              <span className="text-gray-400">Cluster {c.cluster_id} ({c.size} wallets)</span>
              <span className="text-orange-400">{c.supply_pct.toFixed(2)}%</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

const TABS: { id: Tab; label: string }[] = [
  { id: 'whale', label: 'Whale' },
  { id: 'liquidity', label: 'Liquidity' },
  { id: 'exchange', label: 'Exchange' },
  { id: 'clustering', label: 'Clustering' },
]

export default function MetricsBreakdown({ profile }: Props) {
  const [tab, setTab] = useState<Tab>('whale')

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-6">
      <h2 className="text-base font-semibold text-gray-100 mb-4">Metrics Breakdown</h2>
      <div className="flex gap-1 mb-4 bg-gray-800 rounded-lg p-1">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`flex-1 text-xs py-1.5 rounded-md transition-colors ${
              tab === t.id ? 'bg-indigo-600 text-white' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>
      {tab === 'whale' && <WhaleTab profile={profile} />}
      {tab === 'liquidity' && <LiquidityTab profile={profile} />}
      {tab === 'exchange' && <ExchangeTab profile={profile} />}
      {tab === 'clustering' && <ClusteringTab profile={profile} />}
    </div>
  )
}
