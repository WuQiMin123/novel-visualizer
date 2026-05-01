import { create } from "zustand"
import * as api from "../services/api"

export interface GraphNode {
  id: string
  name: string
  type: string
  frequency?: number
  group?: string
}

export interface GraphLink {
  id?: string
  source: string
  target: string
  type: "close" | "hostile" | "other"
  sub_type?: string
  strength?: number
  label?: string
}

interface GraphState {
  nodes: GraphNode[]
  links: GraphLink[]
  loading: boolean

  fetchGraph: (novelId: string, scope?: "full" | "chapter", chapterIndex?: number) => Promise<void>
}

export const TYPE_COLORS: Record<string, string> = {
  close: "#22c55e",
  hostile: "#ef4444",
  other: "#9ca3af",
}

export const TYPE_LABELS: Record<string, string> = {
  close: "亲近",
  hostile: "敌对",
  other: "其他",
}

export const useGraphStore = create<GraphState>((set) => ({
  nodes: [],
  links: [],
  loading: false,

  fetchGraph: async (novelId, scope, chapterIndex) => {
    set({ loading: true })
    try {
      const data = await api.getGraph(novelId, scope || "full", chapterIndex)
      set({
        nodes: data?.nodes ?? [],
        links: data?.links ?? [],
        loading: false,
      })
    } catch {
      set({ loading: false })
    }
  },
}))
