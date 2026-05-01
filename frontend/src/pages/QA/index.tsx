import { useCallback, useRef, useState } from "react"
import { useParams, Link } from "react-router-dom"
import { askQuestion } from "../../services/api"

interface Message {
  role: "user" | "assistant"
  content: string
  chaptersUsed?: string[]
}

export default function QA() {
  const { novelId } = useParams()
  const [question, setQuestion] = useState("")
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "你好！我是 AI 小说助手，你可以问我关于小说情节、人物、设定等方面的问题。" },
  ])
  const [loading, setLoading] = useState(false)
  const listRef = useRef<HTMLDivElement>(null)

  const handleSubmit = useCallback(async () => {
    const q = question.trim()
    if (!q || loading || !novelId) return

    setQuestion("")
    setMessages((prev) => [...prev, { role: "user", content: q }])
    setLoading(true)

    try {
      const result = await askQuestion(novelId, q)
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: result.answer, chaptersUsed: result.chapters_used },
      ])
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `请求失败: ${e instanceof Error ? e.message : "未知错误"}` },
      ])
    } finally {
      setLoading(false)
    }
  }, [question, loading, novelId])

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  if (!novelId) return <div className="p-6">参数错误</div>

  return (
    <div className="flex flex-col h-full">
      {/* header */}
      <div className="flex items-center justify-between px-6 py-3 border-b shrink-0 dark:border-gray-700">
        <h1 className="text-xl font-bold">AI 问答</h1>
        <Link
          to={`/reader/${novelId}`}
          className="text-sm text-blue-500 hover:underline"
        >
          ← 返回阅读
        </Link>
      </div>

      {/* messages */}
      <div ref={listRef} className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[80%] rounded-lg px-4 py-2.5 text-sm leading-relaxed ${
                msg.role === "user"
                  ? "bg-blue-500 text-white"
                  : "bg-gray-100 dark:bg-gray-800 text-gray-900 dark:text-gray-100"
              }`}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
              {msg.chaptersUsed && msg.chaptersUsed.length > 0 && (
                <p className="mt-2 text-xs opacity-60">
                  参考章节: {msg.chaptersUsed.join("、")}
                </p>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 dark:bg-gray-800 rounded-lg px-4 py-2.5 text-sm text-gray-500">
              思考中...
            </div>
          </div>
        )}
      </div>

      {/* input */}
      <div className="border-t dark:border-gray-700 px-6 py-3 shrink-0">
        <div className="flex gap-2">
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入关于小说的问题..."
            rows={2}
            className="flex-1 rounded-lg border dark:border-gray-600 bg-transparent px-3 py-2 text-sm resize-none outline-none focus:ring-2 focus:ring-blue-500"
            disabled={loading}
          />
          <button
            onClick={handleSubmit}
            disabled={loading || !question.trim()}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg text-sm hover:bg-blue-600 disabled:opacity-40 shrink-0 self-end"
          >
            发送
          </button>
        </div>
      </div>
    </div>
  )
}
