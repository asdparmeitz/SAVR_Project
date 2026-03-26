import { useEffect, useRef } from 'react'
import * as d3 from 'd3'

interface Props {
  label: string
  score: number   // 0–1
  size?: number
}

const RISK_COLOR = (s: number) =>
  s < 0.3 ? '#22c55e' : s < 0.6 ? '#f59e0b' : s < 0.8 ? '#f97316' : '#ef4444'

export default function RiskGauge({ label, score, size = 120 }: Props) {
  const ref = useRef<SVGSVGElement>(null)

  useEffect(() => {
    if (!ref.current) return
    const svg = d3.select(ref.current)
    svg.selectAll('*').remove()

    const r = size / 2 - 10
    const cx = size / 2
    const cy = size / 2 + 10

    // Background arc
    const bg = d3.arc()({
      innerRadius: r - 12,
      outerRadius: r,
      startAngle: -Math.PI * 0.75,
      endAngle: Math.PI * 0.75,
    })

    // Foreground arc
    const fg = d3.arc()({
      innerRadius: r - 12,
      outerRadius: r,
      startAngle: -Math.PI * 0.75,
      endAngle: -Math.PI * 0.75 + score * Math.PI * 1.5,
    })

    svg.append('path').attr('d', bg!).attr('fill', '#1e293b').attr('transform', `translate(${cx},${cy})`)
    svg
      .append('path')
      .attr('d', fg!)
      .attr('fill', RISK_COLOR(score))
      .attr('transform', `translate(${cx},${cy})`)

    svg
      .append('text')
      .attr('x', cx)
      .attr('y', cy + 4)
      .attr('text-anchor', 'middle')
      .attr('font-size', 18)
      .attr('font-weight', 700)
      .attr('fill', RISK_COLOR(score))
      .text((score * 100).toFixed(0))

    svg
      .append('text')
      .attr('x', cx)
      .attr('y', cy + 22)
      .attr('text-anchor', 'middle')
      .attr('font-size', 10)
      .attr('fill', '#94a3b8')
      .text(label)
  }, [score, label, size])

  return <svg ref={ref} width={size} height={size} />
}
