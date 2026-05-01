import { useLocation, NavLink } from "react-router-dom"
import { getCurrentNovelId } from "../../utils/novelContext"

const navItems = [
  { to: "/bookshelf", label: "书架", icon: "📚" },
  { to: "/reader", label: "阅读", icon: "📖" },
  { to: "/map", label: "地图", icon: "🗺️" },
  { to: "/timeline", label: "时间线", icon: "📅" },
  { to: "/graph", label: "关系图", icon: "🔗" },
  { to: "/encyclopedia", label: "百科", icon: "📋" },
  { to: "/qa", label: "问答", icon: "💬" },
]

function resolvePath(base: string): string {
  const novelId = getCurrentNovelId()
  if (!novelId) return "/bookshelf"
  // /reader, /map, etc → /reader/{novelId}
  if (base === "/reader" || base === "/map" || base === "/timeline" || base === "/graph" || base === "/encyclopedia" || base === "/qa") {
    return `${base}/${novelId}`
  }
  return base
}

export default function Sidebar() {
  const location = useLocation()

  return (
    <aside className="w-16 bg-gray-900 text-white flex flex-col items-center py-4 gap-2 shrink-0">
      <div className="text-xs font-bold mb-4 tracking-wider">NV</div>
      {navItems.map((item) => {
        const resolved = resolvePath(item.to)
        const isActive = location.pathname.startsWith(item.to === "/bookshelf" ? "/bookshelf" : `${item.to}/`)
        return (
          <NavLink
            key={item.to}
            to={resolved}
            className={`flex items-center justify-center w-10 h-10 rounded-lg text-lg transition-colors ${
              isActive ? "bg-blue-600" : "hover:bg-gray-700"
            }`}
            title={item.label}
          >
            {item.icon}
          </NavLink>
        )
      })}
    </aside>
  )
}
