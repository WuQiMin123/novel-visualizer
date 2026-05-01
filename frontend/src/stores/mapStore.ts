import { create } from "zustand"
import * as api from "../services/api"

export interface LocationNode {
  name: string
  type: string
  description?: string
  parent?: string
  chapter_indices?: number[]
  children?: LocationNode[]
}

interface MapState {
  locations: LocationNode[]
  tree: LocationNode[]
  loading: boolean
  selected: LocationNode | null
  scope: "full" | "chapter"
  spaceLayer: string

  fetchMap: (novelId: string, scope?: "full" | "chapter", chapterIndex?: number) => Promise<void>
  setSelected: (loc: LocationNode | null) => void
  setScope: (scope: "full" | "chapter") => void
  setSpaceLayer: (layer: string) => void
}

function buildTree(locations: LocationNode[]): LocationNode[] {
  const map = new Map(locations.map((l) => [l.name, { ...l, children: [] }]))
  const roots: LocationNode[] = []

  for (const loc of locations) {
    const node = map.get(loc.name)!
    if (loc.parent && map.has(loc.parent)) {
      map.get(loc.parent)!.children!.push(node)
    } else {
      roots.push(node)
    }
  }

  return roots
}

export const useMapStore = create<MapState>((set, get) => ({
  locations: [],
  tree: [],
  loading: false,
  selected: null,
  scope: "full",
  spaceLayer: "main",

  fetchMap: async (novelId, scope, chapterIndex) => {
    set({ loading: true })
    try {
      const data = await api.getMap(novelId, scope || "full", chapterIndex)
      const locations: LocationNode[] = data?.locations ?? []
      const tree = buildTree(locations)
      set({ locations, tree, loading: false, scope: scope || "full" })
    } catch {
      set({ loading: false })
    }
  },

  setSelected: (loc) => set({ selected: loc }),
  setScope: (scope) => set({ scope }),
  setSpaceLayer: (layer) => set({ spaceLayer: layer }),
}))
