import { useQuery } from '@tanstack/react-query'
import { tokensApi, riskApi, graphApi } from '../api/client'

export function useTokens() {
  return useQuery({
    queryKey: ['tokens'],
    queryFn: tokensApi.list,
  })
}

export function useRiskProfile(address: string) {
  return useQuery({
    queryKey: ['risk', address],
    queryFn: () => riskApi.getProfile(address),
    enabled: !!address,
  })
}

export function useExplanation(address: string, enabled = true) {
  return useQuery({
    queryKey: ['explanation', address],
    queryFn: () => riskApi.getExplanation(address),
    enabled: !!address && enabled,
    staleTime: 3_600_000, // 1h matches backend TTL
  })
}

export function useGraphData(address: string) {
  return useQuery({
    queryKey: ['graph', address],
    queryFn: () => graphApi.getSubgraph(address),
    enabled: !!address,
  })
}
