import { useMemo, useRef, useState } from "react"
import type { LocationNode } from "../../../stores/mapStore"

interface Props {
  locations: LocationNode[]
  selected?: LocationNode | null
  onSelect?: (loc: LocationNode) => void
  compact?: boolean
}

// 简单网格布局，按类型分组
function layoutLocations(locations: LocationNode[]) {
  const rows = Math.ceil(locations.length / 4)
  return locations.map((loc, i) => ({
    ...loc,
    x: 80 + (i % 4) * 120,
    y: 60 + Math.floor(i / 4) * 80,
  }))
}

export default function WorldMap({ locations, selected, onSelect, compact }: Props) {
  const svgRef = useRef<SVGSVGElement>(null)
  const [scale, setScale] = useState(1)
  const [pan, setPan] = useState({ x: 0, y: 0 })
  const [dragging, setDragging] = useState(false)
  const dragStart = useRef({ x: 0, y: 0 })

  const laidOut = useMemo(() => layoutLocations(locations), [locations])

  const handleWheel = (e: React.WheelEvent) => {
    const delta = e.deltaY > 0 ? 0.9 : 1.1
    setScale((s) => Math.max(0.3, Math.min(3, s * delta)))
  }

  const handleMouseDown = (e: React.MouseEvent) => {
    setDragging(true)
    dragStart.current = { x: e.clientX - pan.x, y: e.clientY - pan.y }
  }

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!dragging) return
    setPan({ x: e.clientX - dragStart.current.x, y: e.clientY - dragStart.current.y })
  }

  const handleMouseUp = () => setDragging(false)

  const width = compact ? 300 : 600
  const height = compact ? 300 : 400

  if (locations.length === 0) {
    return (
      <svg ref={svgRef} viewBox={`0 0 ${width} ${height}`} className="w-full">
        <text x="50%" y="50%" textAnchor="middle" fill="#999" fontSize="14">
          暂无地图数据
        </text>
      </svg>
    )
  }

  return (
    <svg
      ref={svgRef}
      viewBox={`0 0 ${width} ${height}`}
      className="w-full cursor-grab active:cursor-grabbing"
      onWheel={handleWheel}
      onMouseDown={handleMouseDown}
      onMouseMove={handleMouseMove}
      onMouseUp={handleMouseUp}
      onMouseLeave={handleMouseUp}
    >
      <defs>
        {/* 连线标记 */}
        <marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M0,0 L10,5 L0,10" fill="none" stroke="#999" strokeWidth="1" />
        </marker>
      </defs>

      {/* 背景 */}
      <rect width={width} height={height} fill="#f8f9fa" rx={8} />

      {/* 缩放与平移 */}
      <g transform={`translate(${pan.x}, ${pan.y}) scale(${scale})`}>
        {/* 网格背景 */}
        {Array.from({ length: 8 }, (_, i) => (
          <line key={`v${i}`} x1={i * 80} y1={0} x2={i * 80} y2={height} stroke="#eee" strokeWidth={0.5} />
        ))}
        {Array.from({ length: 6 }, (_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 80} x2={width} y2={i * 80} stroke="#eee" strokeWidth={0.5} />
        ))}

        {/* 父子关系连线 */}
        {laidOut.filter((l) => l.parent).map((loc) => {
          const parent = laidOut.find((l) => l.name === loc.parent)
          if (!parent) return null
          return (
            <line
              key={`link-${loc.name}`}
              x1={parent.x} y1={parent.y}
              x2={loc.x} y2={loc.y}
              stroke="#ccc" strokeWidth={1}
              markerEnd="url(#arrow)"
            />
          )
        })}

        {/* 地点节点 */}
        {laidOut.map((loc) => (
          <g
            key={loc.name}
            transform={`translate(${loc.x}, ${loc.y})`}
            onClick={() => onSelect?.(loc)}
            className="cursor-pointer"
          >
            <circle
              r={selected?.name === loc.name ? 22 : 18}
              fill={selected?.name === loc.name ? "#dbeafe" : "#e8f4f8"}
              stroke={selected?.name === loc.name ? "#3b82f6" : "#93c5fd"}
              strokeWidth={2}
            />
            <text textAnchor="middle" dy="0.3em" fontSize={10} fill="#1e40af">
              {loc.name.length > 4 ? loc.name.slice(0, 4) + ".." : loc.name}
            </text>
          </g>
        ))}
      </g>

      {/* 缩放控制 */}
      {!compact && (
        <g className="zoom-controls">
          <rect x={width - 80} y={10} width={60} height={60} rx={6} fill="white" stroke="#ddd" strokeWidth={1} />
          <text x={width - 50} y={35} textAnchor="middle" fontSize={18} fill="#666"
                className="cursor-pointer" onClick={() => setScale((s) => Math.min(3, s * 1.2))}>
            +
          </text>
          <line x1={width - 70} y1={42} x2={width - 30} y2={42} stroke="#ddd" />
          <text x={width - 50} y={60} textAnchor="middle" fontSize={18} fill="#666"
                className="cursor-pointer" onClick={() => setScale((s) => Math.max(0.3, s / 1.2))}>
            −
          </text>
        </g>
      )}
    </svg>
  )
}
