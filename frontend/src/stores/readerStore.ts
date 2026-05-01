import { create } from "zustand"
import type { Chapter, Novel } from "../services/api"
import * as api from "../services/api"

interface ReaderState {
  novel: Novel | null
  chapters: Chapter[]
  currentIndex: number
  scope: "chapter" | "full"
  sidePanelTab: "map" | "timeline" | "graph" | null
  sidePanelOpen: boolean
  loading: boolean

  loadNovel: (id: string) => Promise<void>
  setChapter: (index: number) => Promise<void>
  setScope: (scope: "chapter" | "full") => void
  setSidePanelTab: (tab: "map" | "timeline" | "graph" | null) => void
  toggleSidePanel: () => void
  nextChapter: () => void
  prevChapter: () => void
}

export const useReaderStore = create<ReaderState>((set, get) => ({
  novel: null,
  chapters: [],
  currentIndex: 1,
  scope: "full",
  sidePanelTab: null,
  sidePanelOpen: false,
  loading: false,

  loadNovel: async (id) => {
    set({ loading: true })
    try {
      const [novel, chapters] = await Promise.all([
        api.getNovel(id),
        api.listChapters(id),
      ])
      const firstIndex = chapters.length > 0 ? chapters[0].index : 1
      set({ novel, chapters, currentIndex: firstIndex, loading: false })
    } catch {
      set({ loading: false })
    }
  },

  setChapter: async (index) => {
    set({ currentIndex: index })
  },

  setScope: (scope) => set({ scope }),

  setSidePanelTab: (tab) => {
    const current = get()
    if (current.sidePanelTab === tab) {
      set({ sidePanelTab: null, sidePanelOpen: false })
    } else {
      set({ sidePanelTab: tab, sidePanelOpen: true })
    }
  },

  toggleSidePanel: () => set((s) => ({ sidePanelOpen: !s.sidePanelOpen })),

  nextChapter: () => {
    const { currentIndex, chapters } = get()
    const max = Math.max(...chapters.map((c) => c.index))
    if (currentIndex < max) {
      set({ currentIndex: currentIndex + 1 })
    }
  },

  prevChapter: () => {
    const { currentIndex } = get()
    if (currentIndex > 0) {
      set({ currentIndex: currentIndex - 1 })
    }
  },
}))
