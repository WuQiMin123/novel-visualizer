import { useEffect, useRef, useState } from "react"
import { useNavigate } from "react-router-dom"
import { useBookshelfStore } from "../../stores/bookshelfStore"
import { setCurrentNovelId } from "../../utils/novelContext"

const STATUS_MAP: Record<string, string> = {
  pending: "等待分析",
  analyzing: "分析中",
  ready: "已就绪",
  error: "错误",
}

const STATUS_COLOR: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  analyzing: "bg-blue-100 text-blue-800",
  ready: "bg-green-100 text-green-800",
  error: "bg-red-100 text-red-800",
}

export default function Bookshelf() {
  const {
    novels, loading, error, search, uploading, uploadProgress,
    setSearch, fetchNovels, uploadNovel, deleteNovel,
  } = useBookshelfStore()

  const navigate = useNavigate()
  const dropRef = useRef<HTMLDivElement>(null)
  const [dragOver, setDragOver] = useState(false)
  const [deleteId, setDeleteId] = useState<string | null>(null)

  useEffect(() => {
    fetchNovels()
  }, [fetchNovels])

  // 拖拽上传
  const handleFile = async (file: File) => {
    const ext = file.name.toLowerCase().slice(file.name.lastIndexOf("."))
    if (ext !== ".txt" && ext !== ".md") {
      alert("仅支持 .txt 和 .md 文件")
      return
    }
    const novel = await uploadNovel(file)
    if (novel) navigate(`/analysis/${novel.id}`)
  }

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  // 搜索过滤
  const filtered = novels.filter(
    (n) =>
      n.title.includes(search) ||
      (n.author && n.author.includes(search))
  )

  return (
    <div className="p-6 max-w-6xl mx-auto">
      {/* 顶栏 */}
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">书架</h1>
        <input
          type="text"
          placeholder="搜索小说..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="px-3 py-1.5 border rounded-lg text-sm w-48 focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-800 dark:border-gray-700"
        />
      </div>

      {/* 错误提示 */}
      {error && (
        <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{error}</div>
      )}

      {/* 上传区域 */}
      <div
        ref={dropRef}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={onDrop}
        onClick={() => {
          const input = document.createElement("input")
          input.type = "file"
          input.accept = ".txt,.md"
          input.onchange = () => {
            if (input.files?.[0]) handleFile(input.files[0])
          }
          input.click()
        }}
        className={`border-2 border-dashed rounded-xl p-8 mb-6 text-center cursor-pointer transition-colors
          ${dragOver ? "border-blue-500 bg-blue-50" : "border-gray-300 hover:border-gray-400 dark:border-gray-600"}`}
      >
        {uploading ? (
          <div>
            <p className="text-sm text-gray-500 mb-2">上传中 {uploadProgress}%</p>
            <div className="w-full bg-gray-200 rounded-full h-2 max-w-xs mx-auto">
              <div
                className="bg-blue-500 h-2 rounded-full transition-all"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          </div>
        ) : (
          <div>
            <p className="text-3xl mb-2">+</p>
            <p className="text-sm text-gray-500">
              拖拽小说文件到此处，或点击选择文件
            </p>
            <p className="text-xs text-gray-400 mt-1">支持 .txt / .md 格式</p>
          </div>
        )}
      </div>

      {/* 加载中 */}
      {loading && <p className="text-gray-400 text-center py-8">加载中...</p>}

      {/* 空状态 */}
      {!loading && filtered.length === 0 && (
        <p className="text-gray-400 text-center py-8">
          {novels.length === 0 ? "还没有小说，上传一本开始吧" : "没有匹配的小说"}
        </p>
      )}

      {/* 卡片网格 */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {filtered.map((novel) => (
          <div
            key={novel.id}
            className="border rounded-xl p-4 hover:shadow-md transition-shadow cursor-pointer dark:border-gray-700 relative group bg-white dark:bg-gray-800"
          >
            {/* 删除按钮 */}
            <button
              onClick={(e) => { e.stopPropagation(); setDeleteId(novel.id) }}
              className="absolute top-2 right-2 w-6 h-6 rounded-full bg-red-500 text-white text-xs opacity-0 group-hover:opacity-100 transition-opacity"
            >
              ×
            </button>

            <div onClick={() => { if (novel.status === "ready") { setCurrentNovelId(novel.id); navigate(`/reader/${novel.id}`) } }}>
              <div className="w-full h-32 bg-gradient-to-br from-blue-50 to-indigo-100 rounded-lg mb-3 flex items-center justify-center">
                <span className="text-3xl text-gray-400">{novel.title[0] || "?"}</span>
              </div>
              <h3 className="font-semibold truncate">{novel.title}</h3>
              <p className="text-xs text-gray-400 truncate">{novel.author || "未知作者"}</p>
              <div className="flex items-center justify-between mt-2">
                <span className={`text-xs px-2 py-0.5 rounded-full ${STATUS_COLOR[novel.status] || ""}`}>
                  {STATUS_MAP[novel.status] || novel.status}
                </span>
                <span className="text-xs text-gray-400">
                  {novel.word_count > 10000
                    ? `${(novel.word_count / 10000).toFixed(1)}w字`
                    : `${novel.word_count}字`}
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* 删除确认 */}
      {deleteId && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50" onClick={() => setDeleteId(null)}>
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 max-w-sm mx-4" onClick={(e) => e.stopPropagation()}>
            <h3 className="text-lg font-semibold mb-2">确认删除</h3>
            <p className="text-sm text-gray-500 mb-4">删除后无法恢复，确定要删除这部小说吗？</p>
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setDeleteId(null)}
                className="px-4 py-2 text-sm rounded-lg border hover:bg-gray-50 dark:border-gray-600"
              >
                取消
              </button>
              <button
                onClick={async () => {
                  await deleteNovel(deleteId)
                  setDeleteId(null)
                }}
                className="px-4 py-2 text-sm rounded-lg bg-red-500 text-white hover:bg-red-600"
              >
                删除
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
