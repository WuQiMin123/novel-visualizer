import { create } from "zustand"
import * as api from "../services/api"

export interface TimelineEvent {
  title: string
  description?: string
  chapter_index: number
  involved_entities?: string[]
  sentiment: "positive" | "negative" | "neutral"
  importance: number
}

interface TimelineState {
  events: TimelineEvent[]
  loading: boolean
  scope: "full" | "chapter"
  currentChapter: number

  fetchTimeline: (novelId: string, scope?: "full" | "chapter", chapterIndex?: number) => Promise<void>
  setScope: (scope: "full" | "chapter") => void
}

const SENTIMENT_LABELS: Record<string, { label: string; color: string }> = {
  positive: { label: "正面", color: "bg-green-100 text-green-700" },
  negative: { label: "负面", color: "bg-red-100 text-red-700" },
  neutral: { label: "中性", color: "bg-gray-100 text-gray-600" },
}

export { SENTIMENT_LABELS }

export const useTimelineStore = create<TimelineState>((set) => ({
  events: [],
  loading: false,
  scope: "full",
  currentChapter: 1,

  fetchTimeline: async (novelId, scope, chapterIndex) => {
    set({ loading: true })
    try {
      const data = await api.getTimeline(novelId, scope || "full", chapterIndex)
      set({
        events: data?.events ?? [],
        loading: false,
        scope: scope || "full",
        currentChapter: chapterIndex || 1,
      })
    } catch {
      set({ loading: false })
    }
  },

  setScope: (scope) => set({ scope }),
}))
