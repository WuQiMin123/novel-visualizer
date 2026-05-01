import { useState } from "react"
import type { LocationNode } from "../../../stores/mapStore"

interface Props {
  nodes: LocationNode[]
  selected?: LocationNode | null
  onSelect: (loc: LocationNode) => void
  depth?: number
}

function TreeNode({ node, selected, onSelect, depth = 0 }: { node: LocationNode } & Props) {
  const [expanded, setExpanded] = useState(true)
  const hasChildren = node.children && node.children.length > 0
  const isSelected = selected?.name === node.name

  return (
    <div>
      <div
        className={`flex items-center gap-1 py-1 px-2 rounded cursor-pointer text-sm hover:bg-gray-100 dark:hover:bg-gray-700
          ${isSelected ? "bg-blue-50 text-blue-600 dark:bg-blue-900/30" : ""}`}
        style={{ paddingLeft: `${12 + depth * 16}px` }}
        onClick={() => onSelect(node)}
      >
        {/* 展开/折叠 */}
        {hasChildren ? (
          <button
            onClick={(e) => { e.stopPropagation(); setExpanded(!expanded) }}
            className="w-4 text-xs text-gray-400"
          >
            {expanded ? "▾" : "▸"}
          </button>
        ) : (
          <span className="w-4" />
        )}

        {/* 类型图标 */}
        <span className="text-xs">
          {node.type === "location" ? "📍" : "📌"}
        </span>

        <span className="truncate">{node.name}</span>

        {/* 章节数标记 */}
        {node.chapter_indices && node.chapter_indices.length > 0 && (
          <span className="text-xs text-gray-400 ml-auto">
            {node.chapter_indices.length}章
          </span>
        )}
      </div>

      {/* 子节点 */}
      {hasChildren && expanded && (
        <div>
          {node.children!.map((child) => (
            <TreeNode
              key={child.name}
              node={child}
              selected={selected}
              onSelect={onSelect}
              depth={depth + 1}
            />
          ))}
        </div>
      )}
    </div>
  )
}

export default function LocationTree(props: Props) {
  const { nodes, selected, onSelect } = props

  if (nodes.length === 0) {
    return <p className="text-gray-400 text-sm text-center py-8">暂无地点数据</p>
  }

  return (
    <div className="space-y-0.5">
      {nodes.map((node) => (
        <TreeNode key={node.name} node={node} selected={selected} onSelect={onSelect} />
      ))}
    </div>
  )
}
