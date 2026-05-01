import { useEffect } from "react"
import { useParams, Link } from "react-router-dom"
import { useMapStore } from "../../stores/mapStore"
import WorldMap from "../../components/visualization/Map/WorldMap"
import LocationTree from "../../components/visualization/Map/LocationTree"

export default function MapView() {
  const { novelId } = useParams()
  const {
    locations, tree, selected, loading,
    fetchMap, setSelected, setSpaceLayer, spaceLayer,
  } = useMapStore()

  useEffect(() => {
    if (novelId) fetchMap(novelId, "full")
  }, [novelId, fetchMap])

  if (!novelId) return <div className="p-6">参数错误</div>

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">世界地图</h1>
        <Link to={`/reader/${novelId}`}
          className="text-sm text-blue-500 hover:underline">
          ← 返回阅读
        </Link>
      </div>

      {/* 空间层切换 */}
      <div className="flex gap-2 mb-4">
        {[
          { id: "main", label: "主世界" },
          { id: "heaven", label: "天界" },
          { id: "underworld", label: "冥界" },
          { id: "sea", label: "海底" },
          { id: "secret", label: "秘境" },
        ].map((layer) => (
          <button
            key={layer.id}
            onClick={() => setSpaceLayer(layer.id)}
            className={`px-3 py-1.5 text-xs rounded-lg border transition-colors
              ${spaceLayer === layer.id
                ? "bg-blue-500 text-white border-blue-500"
                : "hover:bg-gray-50 dark:border-gray-600"
              }`}
          >
            {layer.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="text-gray-400 text-center py-12">加载中...</p>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* 地图 */}
          <div className="lg:col-span-2 bg-white dark:bg-gray-800 border rounded-xl p-4">
            <WorldMap
              locations={locations}
              selected={selected}
              onSelect={setSelected}
            />
          </div>

          {/* 地点层级 */}
          <div className="bg-white dark:bg-gray-800 border rounded-xl p-4">
            <h2 className="font-semibold mb-3 text-sm">地点层级</h2>
            <LocationTree
              nodes={tree}
              selected={selected}
              onSelect={setSelected}
            />

            {selected && (
              <div className="mt-4 pt-3 border-t dark:border-gray-700">
                <h3 className="font-medium text-sm">{selected.name}</h3>
                {selected.description && (
                  <p className="text-xs text-gray-500 mt-1">{selected.description}</p>
                )}
                {selected.parent && (
                  <p className="text-xs text-gray-400 mt-1">归属: {selected.parent}</p>
                )}
                {selected.chapter_indices && selected.chapter_indices.length > 0 && (
                  <p className="text-xs text-gray-400 mt-1">
                    出现章节: {selected.chapter_indices.join(", ")}
                  </p>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
