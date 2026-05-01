import { useMemo } from "react"
import type { TimelineEvent } from "../../../stores/timelineStore"
import { SENTIMENT_LABELS } from "../../../stores/timelineStore"

interface Props {
  events: TimelineEvent[]
  scope: "full" | "chapter"
  currentChapter: number
  onJumpToChapter?: (index: number) => void
}

function EventCard({ event, onJumpToChapter }: { event: TimelineEvent; onJumpToChapter?: (index: number) => void }) {
  const sentiment = SENTIMENT_LABELS[event.sentiment] || SENTIMENT_LABELS.neutral

  return (
    <div className="border-l-2 border-blue-300 pl-3 py-2 mb-3">
      <div className="flex items-start justify-between gap-2">
        <h4 className="text-sm font-medium">{event.title}</h4>
        <span className={`text-xs px-1.5 py-0.5 rounded shrink-0 ${sentiment.color}`}>
          {sentiment.label}
        </span>
      </div>
      {event.description && (
        <p className="text-xs text-gray-500 mt-0.5 line-clamp-2">{event.description}</p>
      )}
      <div className="flex items-center gap-2 mt-1">
        {onJumpToChapter && (
          <button
            onClick={() => onJumpToChapter(event.chapter_index)}
            className="text-xs text-blue-500 hover:underline"
          >
            第{event.chapter_index}章
          </button>
        )}
        {event.involved_entities && event.involved_entities.length > 0 && (
          <span className="text-xs text-gray-400">
            {event.involved_entities.slice(0, 3).join("、")}
            {event.involved_entities.length > 3 && "等"}
          </span>
        )}
      </div>
    </div>
  )
}

export default function EventTimeline({ events, scope, currentChapter, onJumpToChapter }: Props) {
  // 按章节分组（全书模式）
  const grouped = useMemo(() => {
    if (scope !== "full") return null
    const groups: Record<number, TimelineEvent[]> = {}
    for (const ev of events) {
      const ci = ev.chapter_index
      if (!groups[ci]) groups[ci] = []
      groups[ci].push(ev)
    }
    return Object.entries(groups).sort(([a], [b]) => Number(a) - Number(b))
  }, [events, scope])

  if (events.length === 0) {
    return <p className="text-gray-400 text-sm text-center py-8">暂无事件数据</p>
  }

  return (
    <div>
      {/* 本章模式：按重要性排序 */}
      {scope === "chapter" && (
        <div>
          {/* 前情提要（简要） */}
          <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-3 mb-4 text-xs text-gray-500 italic">
            📖 前情提要: 当前第 {currentChapter} 章，共 {events.length} 个事件
          </div>

          {events
            .sort((a, b) => (b.importance || 0) - (a.importance || 0))
            .map((ev, i) => (
              <EventCard key={i} event={ev} onJumpToChapter={onJumpToChapter} />
            ))}
        </div>
      )}

      {/* 全书模式：按章节分组 */}
      {scope === "full" && grouped && (
        <div>
          {grouped.map(([chapter, chapterEvents]) => (
            <div key={chapter} className="mb-4">
              <h3 className="text-xs font-semibold text-gray-500 mb-2 sticky top-0 bg-white dark:bg-gray-900 py-1">
                第{chapter}章
              </h3>
              {chapterEvents
                .sort((a, b) => (b.importance || 0) - (a.importance || 0))
                .map((ev, i) => (
                  <EventCard key={i} event={ev} onJumpToChapter={onJumpToChapter} />
                ))}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
