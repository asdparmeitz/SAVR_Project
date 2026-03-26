import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30_000,
})

export interface TokenSummary {
  address: string
  symbol: string
  name: string
  composite_score: number | null
  risk_level: string | null
  last_ingested: string | null
}

export interface WhaleInfo {
  address: string
  label: string | null
  entity_type: string | null
  pct_of_supply: number
}

export interface PoolInfo {
  address: string
  tvl_usd: number
  fee_tier: number | null
  exchange_name: string | null
}

export interface ClusterInfo {
  cluster_id: string
  size: number
  supply_pct: number
}

export interface TokenRiskProfile {
  token_address: string
  token_symbol: string
  token_name: string
  total_supply: number
  analysis_timestamp: string
  whale_score: number
  whale_share_pct: number
  hhi: number
  holder_count: number
  top_whales: WhaleInfo[]
  liquidity_score: number
  total_tvl_usd: number
  pool_count: number
  pool_hhi: number
  top_lp_share_pct: number
  pools: PoolInfo[]
  exchange_score: number
  top_exchange_name: string | null
  top_exchange_tvl_share_pct: number
  cex_holder_pct: number
  clustering_score: number
  suspicious_cluster_count: number
  top_cluster_supply_pct: number
  notable_clusters: ClusterInfo[]
  composite_score: number
  risk_level: string
}

export interface ExplanationResponse {
  token_address: string
  token_symbol: string
  explanation: string
  composite_score: number
  risk_level: string
  analysis_timestamp: string
}

export interface GraphData {
  nodes: { data: Record<string, unknown> }[]
  edges: { data: Record<string, unknown> }[]
}

export const tokensApi = {
  list: () => api.get<TokenSummary[]>('/tokens').then(r => r.data),
  get: (address: string) => api.get<TokenRiskProfile>(`/tokens/${address}`).then(r => r.data),
}

export const riskApi = {
  getProfile: (address: string) => api.get<TokenRiskProfile>(`/risk/${address}`).then(r => r.data),
  getExplanation: (address: string, regenerate = false) =>
    api.get<ExplanationResponse>(`/risk/${address}/explanation`, { params: { regenerate } }).then(r => r.data),
}

export const graphApi = {
  getSubgraph: (address: string, limit = 50) =>
    api.get<GraphData>(`/graph/${address}/subgraph`, { params: { limit } }).then(r => r.data),
}
