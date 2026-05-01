import { useMemo } from "react"

interface EntitySpan {
  name: string
  type: "character" | "location" | "item" | "organization" | "concept"
  start: number
  end: number
}

interface Props {
  text: string
  entities?: EntitySpan[]
  onEntityClick?: (name: string, type: string) => void
}

const TYPE_COLORS: Record<string, string> = {
  character: "text-amber-600 bg-amber-50 border-b-2 border-amber-400",
  location: "text-blue-600 bg-blue-50 border-b-2 border-blue-400",
  item: "text-purple-600 bg-purple-50 border-b-2 border-purple-400",
  organization: "text-green-600 bg-green-50 border-b-2 border-green-400",
  concept: "text-gray-600 bg-gray-50 border-b-2 border-gray-400",
}

export default function TextRenderer({ text, entities = [], onEntityClick }: Props) {
  const segments = useMemo(() => {
    if (!entities || entities.length === 0) {
      return [{ type: "text", content: text } as const]
    }

    const sorted = [...entities].sort((a, b) => a.start - b.start)
    const parts: { type: string; content: string; entity?: EntitySpan }[] = []
    let pos = 0

    for (const ent of sorted) {
      if (ent.start > pos) {
        parts.push({ type: "text", content: text.slice(pos, ent.start) })
      }
      parts.push({ type: "entity", content: text.slice(ent.start, ent.end), entity: ent })
      pos = ent.end
    }

    if (pos < text.length) {
      parts.push({ type: "text", content: text.slice(pos) })
    }

    return parts
  }, [text, entities])

  if (!text) {
    return <p className="text-gray-400 italic py-8 text-center">暂无可阅读的内容</p>
  }

  return (
    <div className="leading-[1.9] text-base whitespace-pre-wrap font-serif">
      {segments.map((seg, i) =>
        seg.type === "entity" && seg.entity ? (
          <span
            key={i}
            className={`cursor-pointer rounded-sm px-0.5 ${TYPE_COLORS[seg.entity.type] || ""}`}
            onClick={() => onEntityClick?.(seg.entity!.name, seg.entity!.type)}
            title={`${seg.entity.name} (${seg.entity.type})`}
          >
            {seg.content}
          </span>
        ) : (
          <span key={i}>{seg.content}</span>
        )
      )}
    </div>
  )
}
