import { useEffect, useRef, useState } from 'react'
import cytoscape from 'cytoscape'
import cola from 'cytoscape-cola'
import { useGraphData } from '../hooks/useTokens'

cytoscape.use(cola as never)

const NODE_COLORS: Record<string, string> = {
  token: '#6366f1',
  whale: '#ef4444',
  wallet: '#94a3b8',
  pool: '#22c55e',
  exchange: '#f59e0b',
  cex: '#f97316',
}

interface Props {
  address: string
}

export default function GraphVisualization({ address }: Props) {
  const containerRef = useRef<HTMLDivElement>(null)
  const cyRef = useRef<cytoscape.Core | null>(null)
  const { data, isLoading, error } = useGraphData(address)
  const [tooltip, setTooltip] = useState<{ x: number; y: number; text: string } | null>(null)

  useEffect(() => {
    if (!containerRef.current || !data) return

    if (cyRef.current) {
      cyRef.current.destroy()
    }

    const cy = cytoscape({
      container: containerRef.current,
      elements: [...data.nodes, ...data.edges],
      style: [
        {
          selector: 'node',
          style: {
            'background-color': (ele: cytoscape.NodeSingular) => {
              const et = ele.data('entity_type') as string
              return NODE_COLORS[et] ?? NODE_COLORS.wallet
            },
            label: 'data(display_name)',
            color: '#e2e8f0',
            'font-size': 10,
            'text-valign': 'bottom',
            'text-margin-y': 4,
            width: (ele: cytoscape.NodeSingular) => {
              const pct = ele.data('pct_of_supply') as number
              return Math.max(20, Math.min(50, 20 + pct * 2))
            },
            height: (ele: cytoscape.NodeSingular) => {
              const pct = ele.data('pct_of_supply') as number
              return Math.max(20, Math.min(50, 20 + pct * 2))
            },
          },
        },
        {
          selector: 'edge',
          style: {
            width: 1,
            'line-color': '#334155',
            'target-arrow-color': '#334155',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            opacity: 0.6,
          },
        },
        {
          selector: ':selected',
          style: {
            'border-width': 2,
            'border-color': '#f8fafc',
          },
        },
      ],
      layout: {
        name: 'cola',
        animate: true,
        randomize: false,
        maxSimulationTime: 3000,
      } as never,
    })

    cy.on('tap', 'node', (evt) => {
      const node = evt.target
      const pos = evt.renderedPosition
      const et = node.data('entity_type')
      const pct = node.data('pct_of_supply')
      const name = node.data('display_name')
      const id = node.data('id') as string
      setTooltip({
        x: pos.x,
        y: pos.y,
        text: `${name}\n${et}${pct > 0 ? ` — ${Number(pct).toFixed(2)}%` : ''}\n${id.slice(0, 16)}…`,
      })
    })

    cy.on('tap', (evt) => {
      if (evt.target === cy) setTooltip(null)
    })

    cyRef.current = cy

    return () => {
      cy.destroy()
      cyRef.current = null
    }
  }, [data])

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
      <h2 className="text-base font-semibold text-gray-100 mb-3">On-Chain Graph</h2>

      <div className="flex gap-4 mb-3 flex-wrap text-xs text-gray-400">
        {Object.entries(NODE_COLORS).map(([type, color]) => (
          <span key={type} className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full inline-block" style={{ background: color }} />
            {type}
          </span>
        ))}
      </div>

      <div className="relative">
        {isLoading && (
          <div className="flex items-center justify-center h-64 text-gray-500 text-sm">Loading graph…</div>
        )}
        {error && (
          <div className="flex items-center justify-center h-64 text-red-400 text-sm">Graph unavailable</div>
        )}
        <div
          ref={containerRef}
          className="w-full rounded-lg bg-gray-950"
          style={{ height: 400, display: data ? 'block' : 'none' }}
        />
        {tooltip && (
          <div
            className="absolute pointer-events-none bg-gray-800 border border-gray-700 rounded px-3 py-2 text-xs text-gray-200 whitespace-pre"
            style={{ left: tooltip.x + 12, top: tooltip.y + 12 }}
          >
            {tooltip.text}
          </div>
        )}
      </div>
    </div>
  )
}
