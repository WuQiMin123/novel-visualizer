import { useEffect, useState } from "react"
import { useParams, Link } from "react-router-dom"
import { useGraphStore } from "../../stores/graphStore"
import RelationGraph from "../../components/visualization/Graph/RelationGraph"

export default function GraphView() {
  const { novelId } = useParams()
  const { nodes, links, loading, fetchGraph } = useGraphStore()
  const [scope, setScope] = useState<"full" | "chapter">("full")

  useEffect(() => {
    if (novelId) fetchGraph(novelId, scope)
  }, [novelId, scope, fetchGraph])

  if (!novelId) return <div className="p-6">参数错误</div>

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">人物关系图谱</h1>
        <Link to={`/reader/${novelId}`}
          className="text-sm text-blue-500 hover:underline">
          ← 返回阅读
        </Link>
      </div>

      {/* scope toggle */}
      <div className="flex bg-gray-100 rounded-lg p-0.5 w-fit mb-6 dark:bg-gray-800">
        <button
          onClick={() => setScope("chapter")}
          className={`px-3 py-1.5 text-sm rounded-md ${
            scope === "chapter" ? "bg-white shadow dark:bg-gray-700" : ""
          }`}
        >
          本章
        </button>
        <button
          onClick={() => setScope("full")}
          className={`px-3 py-1.5 text-sm rounded-md ${
            scope === "full" ? "bg-white shadow dark:bg-gray-700" : ""
          }`}
        >
          全书
        </button>
      </div>

      {loading ? (
        <p className="text-gray-400 text-center py-12">加载中...</p>
      ) : (
        <div className="bg-white dark:bg-gray-800 border rounded-xl p-4 flex justify-center">
          <RelationGraph nodes={nodes} links={links} />
        </div>
      )}
    </div>
  )
}
