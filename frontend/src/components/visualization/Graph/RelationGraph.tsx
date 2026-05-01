import { useMemo, useRef, useState } from "react"
import type { GraphNode, GraphLink } from "../../../stores/graphStore"
import { TYPE_COLORS, TYPE_LABELS } from "../../../stores/graphStore"

interface Props {
  nodes: GraphNode[]
  links: GraphLink[]
  compact?: boolean
}

interface LayoutNode extends GraphNode {
  x: number
  y: number
  r: number
}

const RADIUS = 120
const CENTER = 160

function circularLayout(nodes: GraphNode[], links: GraphLink[]): LayoutNode[] {
  const maxFreq = Math.max(...nodes.map((n) => n.frequency || 1), 1)
  const connected = new Set<string>()

  for (const link of links) {
    connected.add(typeof link.source === "string" ? link.source : link.source.id)
    connected.add(typeof link.target === "string" ? link.target : link.target.id)
  }

  // 有连接的节点放前面，无连接的放后面
  const sorted = [...nodes].sort((a, b) => {
    const aConn = connected.has(a.id) ? 0 : 1
    const bConn = connected.has(b.id) ? 0 : 1
    return aConn - bConn
  })

  const count = sorted.length
  return sorted.map((node, i) => {
    const angle = (2 * Math.PI * i) / count - Math.PI / 2
    const r = Math.min(RADIUS, 10 + (RADIUS - 10) * (count > 1 ? i / (count - 1) : 0.5))
    return {
      ...node,
      x: CENTER + Math.cos(angle) * r,
      y: CENTER + Math.sin(angle) * r,
      r: 6 + ((node.frequency || 1) / maxFreq) * 14,
    }
  })
}

export default function RelationGraph({ nodes, links, compact }: Props) {
  const svgRef = useRef<SVGSVGElement>(null)
  const [hovered, setHovered] = useState<string | null>(null)
  const [scale, setScale] = useState(1)
  const [pan, setPan] = useState({ x: 0, y: 0 })

  const laidOut = useMemo(() => circularLayout(nodes, links), [nodes, links])
  const nodeMap = useMemo(() => new Map(laidOut.map((n) => [n.id, n])), [laidOut])

  // 与悬停节点相连的边和节点
  const hoveredLinks = useMemo(() => {
    if (!hovered) return new Set()
    const set = new Set<string>()
    for (const link of links) {
      const src = typeof link.source === "string" ? link.source : link.source.id
      const tgt = typeof link.target === "string" ? link.target : link.target.id
      if (src === hovered || tgt === hovered) {
        set.add(`${src}→${tgt}`)
        set.add(src)
        set.add(tgt)
      }
    }
    return set
  }, [hovered, links])

  const width = compact ? 300 : 320
  const height = compact ? 300 : 320

  if (nodes.length === 0) {
    return (
      <svg ref={svgRef} viewBox={`0 0 ${width} ${height}`} className="w-full">
        <text x="50%" y="50%" textAnchor="middle" fill="#999" fontSize="14">
          暂无关系数据
        </text>
      </svg>
    )
  }

  return (
    <div>
      {/* 图例 */}
      <div className="flex justify-center gap-4 mb-2 text-xs">
        {(["close", "hostile", "other"] as const).map((t) => (
          <span key={t} className="flex items-center gap-1">
            <span className="w-3 h-0.5 inline-block" style={{ background: TYPE_COLORS[t] }} />
            {TYPE_LABELS[t]}
          </span>
        ))}
      </div>

      <svg
        ref={svgRef}
        viewBox={`0 0 ${width} ${height}`}
        className="w-full"
      >
        <rect width={width} height={height} fill="#fafafa" rx={8} />

        <g transform={`translate(${pan.x}, ${pan.y}) scale(${scale})`}>
          {/* 边 */}
          {links.map((link, i) => {
            const srcId = typeof link.source === "string" ? link.source : link.source.id
            const tgtId = typeof link.target === "string" ? link.target : link.target.id
            const src = nodeMap.get(srcId)
            const tgt = nodeMap.get(tgtId)
            if (!src || !tgt) return null

            const linkKey = `${srcId}→${tgtId}`
            const isHovered = hovered === null || hoveredLinks.has(linkKey)
            const isDimmed = hovered !== null && !hoveredLinks.has(linkKey) && !hoveredLinks.has(srcId) && !hoveredLinks.has(tgtId)

            return (
              <g key={i} opacity={isDimmed ? 0.1 : 0.8}>
                <line
                  x1={src.x} y1={src.y} x2={tgt.x} y2={tgt.y}
                  stroke={TYPE_COLORS[link.type] || TYPE_COLORS.other}
                  strokeWidth={(link.strength || 1) * 2}
                  strokeOpacity={0.6}
                />
                {/* 标签 */}
                {link.label && (
                  <text
                    x={(src.x + tgt.x) / 2}
                    y={(src.y + tgt.y) / 2 - 4}
                    textAnchor="middle"
                    fontSize={8}
                    fill="#666"
                  >
                    {link.label}
                  </text>
                )}
              </g>
            )
          })}

          {/* 节点 */}
          {laidOut.map((node) => {
            const isHovered = hovered === node.id
            const isConnected = hovered === null || hoveredLinks.has(node.id)
            const isDimmed = hovered !== null && !isConnected

            return (
              <g
                key={node.id}
                transform={`translate(${node.x}, ${node.y})`}
                onMouseEnter={() => setHovered(node.id)}
                onMouseLeave={() => setHovered(null)}
                className="cursor-pointer"
                opacity={isDimmed ? 0.2 : 1}
              >
                <circle
                  r={node.r}
                  fill={isHovered ? "#dbeafe" : "#e0e7ff"}
                  stroke={isHovered ? "#3b82f6" : "#6366f1"}
                  strokeWidth={isHovered ? 2.5 : 1.5}
                />
                <text
                  textAnchor="middle"
                  dy="0.3em"
                  fontSize={node.frequency && node.frequency > 50 ? 10 : 8}
                  fill="#4338ca"
                >
                  {node.name.length > 4 ? node.name.slice(0, 4) + ".." : node.name}
                </text>

                {/* 悬停提示 */}
                {isHovered && (
                  <g transform={`translate(0, ${-node.r - 20})`}>
                    <rect x={-40} y={-12} width={80} height={20} rx={4} fill="#1f2937" />
                    <text textAnchor="middle" dy="3" fontSize={10} fill="white">
                      {node.name}
                    </text>
                  </g>
                )}
              </g>
            )
          })}
        </g>
      </svg>
    </div>
  )
}
