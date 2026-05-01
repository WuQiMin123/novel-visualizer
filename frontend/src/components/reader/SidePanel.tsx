import { ReactNode } from "react"

interface Props {
  tab: "map" | "timeline" | "graph" | null
  open: boolean
  onTabChange: (tab: "map" | "timeline" | "graph" | null) => void
  children?: ReactNode
}

const TABS: { id: "map" | "timeline" | "graph"; label: string; icon: string }[] = [
  { id: "map", label: "地图", icon: "🗺" },
  { id: "timeline", label: "时间线", icon: "📅" },
  { id: "graph", label: "关系图", icon: "🔗" },
]

export default function SidePanel({ tab, open, onTabChange, children }: Props) {
  return (
    <div className="flex flex-col h-full">
      {/* Tab 按钮 */}
      <div className="flex border-b dark:border-gray-700 shrink-0">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => onTabChange(t.id)}
            className={`flex-1 py-2.5 text-xs flex items-center justify-center gap-1 transition-colors
              ${tab === t.id
                ? "border-b-2 border-blue-500 text-blue-600 font-medium"
                : "text-gray-400 hover:text-gray-600"
              }`}
          >
            <span>{t.icon}</span>
            <span className="hidden sm:inline">{t.label}</span>
          </button>
        ))}
      </div>

      {/* 面板内容 */}
      <div className="flex-1 overflow-y-auto p-3">
        {!open || !tab ? (
          <p className="text-gray-400 text-sm text-center py-12">
            选择一个 Tab 查看可视化
          </p>
        ) : (
          children || (
            <p className="text-gray-400 text-sm text-center py-12">
              {tab === "map" && "地图数据加载中..."}
              {tab === "timeline" && "时间线数据加载中..."}
              {tab === "graph" && "关系图数据加载中..."}
            </p>
          )
        )}
      </div>
    </div>
  )
}
