import { create } from "zustand"
import type { Novel } from "../services/api"
import * as api from "../services/api"

interface BookshelfState {
  novels: Novel[]
  loading: boolean
  error: string | null
  search: string
  uploading: boolean
  uploadProgress: number

  setSearch: (q: string) => void
  fetchNovels: () => Promise<void>
  uploadNovel: (file: File) => Promise<Novel | null>
  deleteNovel: (id: string) => Promise<void>
}

export const useBookshelfStore = create<BookshelfState>((set, get) => ({
  novels: [],
  loading: false,
  error: null,
  search: "",
  uploading: false,
  uploadProgress: 0,

  setSearch: (q) => set({ search: q }),

  fetchNovels: async () => {
    set({ loading: true, error: null })
    try {
      const novels = await api.listNovels()
      set({ novels, loading: false })
    } catch (e: any) {
      set({ error: e.message, loading: false })
    }
  },

  uploadNovel: async (file) => {
    set({ uploading: true, uploadProgress: 0, error: null })
    try {
      const novel = await api.uploadNovel(file, (pct) => set({ uploadProgress: pct }))
      set((s) => ({ novels: [novel, ...s.novels], uploading: false }))
      return novel
    } catch (e: any) {
      set({ error: e.message, uploading: false })
      return null
    }
  },

  deleteNovel: async (id) => {
    try {
      await api.deleteNovel(id)
      set((s) => ({ novels: s.novels.filter((n) => n.id !== id) }))
    } catch (e: any) {
      set({ error: e.message })
    }
  },
}))
