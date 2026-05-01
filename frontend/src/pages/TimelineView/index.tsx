import { useEffect, useState } from "react"
import { useParams, Link } from "react-router-dom"
import { useTimelineStore } from "../../stores/timelineStore"
import EventTimeline from "../../components/visualization/Timeline/EventTimeline"

export default function TimelineView() {
  const { novelId } = useParams()
  const { events, loading, fetchTimeline } = useTimelineStore()
  const [scope, setScope] = useState<"full" | "chapter">("full")

  useEffect(() => {
    if (novelId) fetchTimeline(novelId, scope)
  }, [novelId, scope, fetchTimeline])

  if (!novelId) return <div className="p-6">参数错误</div>

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">事件时间线</h1>
        <Link to={`/reader/${novelId}`}
          className="text-sm text-blue-500 hover:underline">
          ← 返回阅读
        </Link>
      </div>

      {/* 范围切换 */}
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
        <EventTimeline
          events={events}
          scope={scope}
          currentChapter={1}
        />
      )}
    </div>
  )
}
