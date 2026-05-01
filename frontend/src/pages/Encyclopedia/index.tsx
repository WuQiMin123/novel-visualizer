import { useCallback, useEffect, useState } from "react"
import { useParams, Link } from "react-router-dom"
import { getExportUrl, request } from "../../services/api"

interface EntityItem {
  id: string
  name: string
  type: string
  description?: string
  aliases?: string[]
  frequency: number
  chapter_indices?: number[]
  first_chapter?: number | null
}

interface RelationItem {
  id: string
  source: string
  target: string
  type: string
  sub_type?: string
  strength: number
  chapter_indices?: number[]
}

const TYPE_LABELS: Record<string, string> = {
  character: "人物",
  location: "地点",
  item: "物品",
  organization: "组织",
  concept: "概念",
}

const RELATION_LABELS: Record<string, string> = {
  close: "亲近",
  hostile: "敌对",
  other: "其他",
}

export default function Encyclopedia() {
  const { novelId } = useParams()
  const [tab, setTab] = useState<"export" | "entities" | "relations">("export")
  const [entities, setEntities] = useState<EntityItem[]>([])
  const [relations, setRelations] = useState<RelationItem[]>([])
  const [entityType, setEntityType] = useState<string>("all")
  const [loading, setLoading] = useState(false)

  const fetchEntities = useCallback(async () => {
    if (!novelId) return
    setLoading(true)
    try {
      const params = entityType === "all" ? "" : `?type=${entityType}`
      const json = await request<{ data: EntityItem[] }>(`/novels/${novelId}/entities${params}`)
      setEntities(json.data ?? [])
    } catch {
      setEntities([])
    } finally {
      setLoading(false)
    }
  }, [novelId, entityType])

  const fetchRelations = useCallback(async () => {
    if (!novelId) return
    try {
      const json = await request<{ data: { links: RelationItem[] } }>(`/novels/${novelId}/graph?scope=full`)
      setRelations(json.data?.links ?? [])
    } catch {
      setRelations([])
    }
  }, [novelId])

  useEffect(() => {
    if (tab === "entities") fetchEntities()
    if (tab === "relations") fetchRelations()
  }, [tab, fetchEntities, fetchRelations])

  const handleDeleteEntity = async (id: string) => {
    if (!novelId) return
    try {
      await request(`/novels/${novelId}/entities/${id}`, { method: "DELETE" })
      fetchEntities()
    } catch { /* ignore */ }
  }

  const handleDeleteRelation = async (id: string) => {
    if (!novelId) return
    try {
      await request(`/novels/${novelId}/relations/${id}`, { method: "DELETE" })
      fetchRelations()
    } catch { /* ignore */ }
  }

  if (!novelId) return <div className="p-6">参数错误</div>

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">百科 / 数据管理</h1>
        <Link to={`/reader/${novelId}`} className="text-sm text-blue-500 hover:underline">
          ← 返回阅读
        </Link>
      </div>

      {/* tabs */}
      <div className="flex gap-1 bg-gray-100 dark:bg-gray-800 rounded-lg p-0.5 w-fit mb-6">
        {(["export", "entities", "relations"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-3 py-1.5 text-sm rounded-md ${
              tab === t ? "bg-white shadow dark:bg-gray-700" : ""
            }`}
          >
            {t === "export" ? "导出" : t === "entities" ? "实体" : "关系"}
          </button>
        ))}
      </div>

      {/* export tab */}
      {tab === "export" && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border dark:border-gray-700 p-6">
          <h2 className="text-lg font-semibold mb-4">导出设定集</h2>
          <p className="text-sm text-gray-500 mb-6">
            将小说的人物、地点、关系、事件等设定数据导出为结构化文档。
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <a href={getExportUrl(novelId, "markdown")}
              className="block border dark:border-gray-700 rounded-lg p-4 hover:border-blue-500 transition-colors">
              <h3 className="font-medium mb-1">Markdown 格式</h3>
              <p className="text-xs text-gray-500">适合阅读和分享的可读文档格式。</p>
            </a>
            <a href={getExportUrl(novelId, "json")}
              className="block border dark:border-gray-700 rounded-lg p-4 hover:border-blue-500 transition-colors">
              <h3 className="font-medium mb-1">JSON 格式</h3>
              <p className="text-xs text-gray-500">结构化数据格式，适合程序处理。</p>
            </a>
          </div>
        </div>
      )}

      {/* entities tab */}
      {tab === "entities" && (
        <div>
          <div className="flex items-center gap-2 mb-4">
            <select
              value={entityType}
              onChange={(e) => setEntityType(e.target.value)}
              className="text-sm rounded-lg border dark:border-gray-600 bg-transparent px-2 py-1"
            >
              <option value="all">全部类型</option>
              {Object.entries(TYPE_LABELS).map(([k, v]) => (
                <option key={k} value={k}>{v}</option>
              ))}
            </select>
            <span className="text-xs text-gray-400">{entities.length} 条</span>
          </div>

          {loading ? (
            <p className="text-gray-400 text-center py-8">加载中...</p>
          ) : entities.length === 0 ? (
            <p className="text-gray-400 text-center py-8">暂无数据</p>
          ) : (
            <div className="space-y-2">
              {entities.map((e) => (
                <div key={e.id}
                  className="bg-white dark:bg-gray-900 border dark:border-gray-700 rounded-lg p-3 flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-sm">{e.name}</span>
                      <span className="text-xs px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 text-gray-500">
                        {TYPE_LABELS[e.type] || e.type}
                      </span>
                      {e.frequency > 0 && (
                        <span className="text-xs text-gray-400">{e.frequency}次</span>
                      )}
                    </div>
                    {e.aliases && e.aliases.length > 0 && (
                      <p className="text-xs text-gray-400 mt-0.5">别名: {e.aliases.join("、")}</p>
                    )}
                    {e.description && (
                      <p className="text-xs text-gray-500 mt-0.5 line-clamp-2">{e.description}</p>
                    )}
                  </div>
                  <button
                    onClick={() => handleDeleteEntity(e.id)}
                    className="text-xs text-red-400 hover:text-red-600 shrink-0"
                  >
                    删除
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* relations tab */}
      {tab === "relations" && (
        <div>
          <p className="text-xs text-gray-400 mb-4">{relations.length} 条关系</p>
          {relations.length === 0 ? (
            <p className="text-gray-400 text-center py-8">暂无数据</p>
          ) : (
            <div className="space-y-2">
              {relations.map((r) => (
                <div key={r.id}
                  className="bg-white dark:bg-gray-900 border dark:border-gray-700 rounded-lg p-3 flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-sm">{r.source}</span>
                      <span className={`text-xs px-1.5 py-0.5 rounded ${
                        r.type === "close" ? "bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300" :
                        r.type === "hostile" ? "bg-red-100 text-red-700 dark:bg-red-900 dark:text-red-300" :
                        "bg-gray-100 text-gray-500 dark:bg-gray-800"
                      }`}>
                        {RELATION_LABELS[r.type] || r.type}
                      </span>
                      <span className="text-sm">{r.target}</span>
                      {r.strength && <span className="text-xs text-gray-400">强度: {r.strength.toFixed(1)}</span>}
                    </div>
                    {r.sub_type && (
                      <p className="text-xs text-gray-400 mt-0.5">子类型: {r.sub_type}</p>
                    )}
                  </div>
                  <button
                    onClick={() => handleDeleteRelation(r.id)}
                    className="text-xs text-red-400 hover:text-red-600 shrink-0"
                  >
                    删除
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
