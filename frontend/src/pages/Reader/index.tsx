import { useCallback, useEffect, useState } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { useReaderStore } from "../../stores/readerStore"
import { useMapStore } from "../../stores/mapStore"
import { useTimelineStore } from "../../stores/timelineStore"
import { useGraphStore } from "../../stores/graphStore"
import RelationGraph from "../../components/visualization/Graph/RelationGraph"
import ChapterNav from "../../components/reader/ChapterNav"
import TextRenderer from "../../components/reader/TextRenderer"
import SidePanel from "../../components/reader/SidePanel"
import LocationTree from "../../components/visualization/Map/LocationTree"
import WorldMap from "../../components/visualization/Map/WorldMap"
import * as api from "../../services/api"
import { setCurrentNovelId } from "../../utils/novelContext"

export default function Reader() {
  const { novelId } = useParams()
  const navigate = useNavigate()
  const {
    novel, chapters, currentIndex, scope, sidePanelTab, sidePanelOpen,
    loading, loadNovel, setChapter, setScope, setSidePanelTab,
    nextChapter, prevChapter,
  } = useReaderStore()

  const {
    locations: mapLocations, tree: mapTree, selected: mapSelected,
    loading: mapLoading, fetchMap, setSelected: setMapSelected,
  } = useMapStore()

  const {
    events: timelineEvents, loading: timelineLoading, fetchTimeline,
  } = useTimelineStore()

  const {
    nodes: graphNodes, links: graphLinks, loading: graphLoading, fetchGraph,
  } = useGraphStore()

  const [chapterContent, setChapterContent] = useState("")
  const [contentLoading, setContentLoading] = useState(false)

  // 加载小说数据
  useEffect(() => {
    if (novelId) {
      setCurrentNovelId(novelId)
      loadNovel(novelId)
    }
  }, [novelId, loadNovel])

  // 加载章节内容（带 AbortController 防止竞态）
  useEffect(() => {
    if (!novelId) return
    const controller = new AbortController()
    setContentLoading(true)
    api.getChapter(novelId, currentIndex)
      .then((ch) => {
        if (!controller.signal.aborted) setChapterContent(ch.content || "")
      })
      .catch(() => {
        if (!controller.signal.aborted) setChapterContent("")
      })
      .finally(() => setContentLoading(false))
    return () => controller.abort()
  }, [novelId, currentIndex])

  // 侧边 Tab 切换时加载数据
  useEffect(() => {
    if (!novelId || !sidePanelOpen || !sidePanelTab) return
    if (sidePanelTab === "map") {
      fetchMap(novelId, scope, scope === "chapter" ? currentIndex : undefined)
    }
    if (sidePanelTab === "timeline") {
      fetchTimeline(novelId, scope, scope === "chapter" ? currentIndex : undefined)
    }
    if (sidePanelTab === "graph") {
      fetchGraph(novelId, scope, scope === "chapter" ? currentIndex : undefined)
    }
  }, [novelId, sidePanelTab, sidePanelOpen, scope, currentIndex, fetchMap, fetchTimeline, fetchGraph])

  const renderPanelContent = useCallback(() => {
    if (!sidePanelTab) return null

    switch (sidePanelTab) {
      case "map":
        return (
          <div className="space-y-3">
            {/* 全屏按钮 */}
            <div className="flex justify-end">
              <button
                onClick={() => navigate(`/map/${novelId}`)}
                className="text-xs text-blue-500 hover:underline"
              >
                全屏查看 →
              </button>
            </div>

            {/* 地图预览 */}
            <WorldMap
              locations={mapLocations}
              selected={mapSelected}
              onSelect={setMapSelected}
              compact
            />

            {/* 地点详情 */}
            {mapSelected && (
              <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-3 text-sm">
                <h4 className="font-medium mb-1">{mapSelected.name}</h4>
                {mapSelected.description && (
                  <p className="text-gray-500 text-xs mb-1">{mapSelected.description}</p>
                )}
                {mapSelected.parent && (
                  <p className="text-xs text-gray-400">归属: {mapSelected.parent}</p>
                )}
                {mapSelected.chapter_indices && mapSelected.chapter_indices.length > 0 && (
                  <p className="text-xs text-gray-400">
                    出现章节: {mapSelected.chapter_indices.join(", ")}
                  </p>
                )}
              </div>
            )}

            {/* 地点树 */}
            <div>
              <h4 className="text-xs font-medium text-gray-500 mb-1">地点层级</h4>
              {mapLoading ? (
                <p className="text-xs text-gray-400">加载中...</p>
              ) : (
                <LocationTree
                  nodes={mapTree}
                  selected={mapSelected}
                  onSelect={setMapSelected}
                />
              )}
            </div>
          </div>
        )

      case "timeline":
        return timelineLoading ? (
          <p className="text-gray-400 text-sm text-center py-12">加载中...</p>
        ) : (
          <EventTimeline
            events={timelineEvents}
            scope={scope}
            currentChapter={currentIndex}
            onJumpToChapter={setChapter}
          />
        )

      case "graph":
        return graphLoading ? (
          <p className="text-gray-400 text-sm text-center py-12">加载中...</p>
        ) : (
          <RelationGraph nodes={graphNodes} links={graphLinks} compact />
        )

      default:
        return null
    }
  }, [sidePanelTab, scope, mapLocations, mapTree, mapSelected, mapLoading, timelineEvents, timelineLoading, graphNodes, graphLinks, graphLoading, setMapSelected, navigate, novelId])

  if (!novelId) return <div className="p-6">参数错误</div>

  return (
    <div className="flex h-full">
      {/* 阅读区 */}
      <div className={`flex flex-col h-full ${sidePanelOpen ? "w-[70%]" : "flex-1"}`}>
        {/* 顶栏 */}
        <div className="flex items-center justify-between px-4 py-2 border-b shrink-0 dark:border-gray-700 bg-white dark:bg-gray-900">
          <div className="flex items-center gap-3">
            <h1 className="font-semibold text-sm truncate max-w-[200px]">
              {novel?.title || "加载中..."}
            </h1>
            <div className="flex bg-gray-100 rounded-lg p-0.5 dark:bg-gray-800">
              <button
                onClick={() => setScope("chapter")}
                className={`px-2.5 py-1 text-xs rounded-md transition-colors ${
                  scope === "chapter" ? "bg-white shadow dark:bg-gray-700" : ""
                }`}
              >
                本章
              </button>
              <button
                onClick={() => setScope("full")}
                className={`px-2.5 py-1 text-xs rounded-md transition-colors ${
                  scope === "full" ? "bg-white shadow dark:bg-gray-700" : ""
                }`}
              >
                全书
              </button>
            </div>
          </div>
          <ChapterNav
            chapters={chapters}
            currentIndex={currentIndex}
            onChange={setChapter}
            onPrev={prevChapter}
            onNext={nextChapter}
          />
        </div>

        {/* 正文 */}
        <div className="flex-1 overflow-y-auto px-6 py-4 max-w-3xl mx-auto w-full">
          {loading || contentLoading ? (
            <p className="text-gray-400 text-center py-12">加载中...</p>
          ) : (
            <TextRenderer text={chapterContent} />
          )}
        </div>
      </div>

      {/* 侧边面板 */}
      {sidePanelOpen && (
        <div className="w-[30%] border-l dark:border-gray-700 bg-white dark:bg-gray-900 flex flex-col">
          <SidePanel tab={sidePanelTab} open={sidePanelOpen} onTabChange={setSidePanelTab}>
            {renderPanelContent()}
          </SidePanel>
        </div>
      )}

      {/* 展开按钮 */}
      {!sidePanelOpen && (
        <button
          onClick={() => setSidePanelTab("map")}
          className="fixed right-0 top-1/2 -translate-y-1/2 bg-white dark:bg-gray-800 border rounded-l-lg px-2 py-4 shadow text-xs opacity-60 hover:opacity-100"
        >
          ☰
        </button>
      )}
    </div>
  )
}
