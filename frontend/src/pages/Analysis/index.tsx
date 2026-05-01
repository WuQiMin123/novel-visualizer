import { useEffect, useState } from "react"
import { useParams, useNavigate } from "react-router-dom"
import AnalysisProgress from "../../components/AnalysisProgress"
import * as api from "../../services/api"
import { setCurrentNovelId } from "../../utils/novelContext"

export default function Analysis() {
  const { novelId } = useParams()
  const navigate = useNavigate()
  const [progress, setProgress] = useState(0)
  const [phase, setPhase] = useState("idle")
  const [isRunning, setIsRunning] = useState(false)
  const [isPaused, setIsPaused] = useState(false)
  const [novel, setNovel] = useState<api.Novel | null>(null)

  useEffect(() => {
    if (!novelId) return
    let cancelled = false
    let redirectTimer: ReturnType<typeof setTimeout> | null = null
    let pollInterval: ReturnType<typeof setInterval> | null = null

    setCurrentNovelId(novelId)
    api.getNovel(novelId).then(setNovel)

    const startAnalysis = async () => {
      await api.startAnalysis(novelId)
      if (cancelled) return
      setIsRunning(true)

      pollInterval = setInterval(async () => {
        try {
          const p = await api.getAnalysisProgress(novelId)
          if (cancelled) return
          setProgress(p.progress)
          setPhase(p.phase)
          setIsPaused(p.phase === "paused")
          if (p.phase === "completed" || p.phase === "failed") {
            setIsRunning(false)
            if (pollInterval) clearInterval(pollInterval)
            pollInterval = null
            if (p.phase === "completed" && !cancelled) {
              redirectTimer = setTimeout(() => navigate(`/reader/${novelId}`), 1500)
            }
          }
        } catch {
          if (pollInterval) clearInterval(pollInterval)
          pollInterval = null
        }
      }, 1000)
    }

    startAnalysis()

    return () => {
      cancelled = true
      if (pollInterval) clearInterval(pollInterval)
      if (redirectTimer) clearTimeout(redirectTimer)
    }
  }, [novelId, navigate])

  const handlePause = async () => {
    if (novelId) await api.pauseAnalysis(novelId)
  }

  if (!novelId) return <div className="p-6">参数错误</div>

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-2">{novel?.title || "分析中"}</h1>
      <p className="text-sm text-gray-500 mb-6">
        {phase === "completed" ? "分析完成，即将进入阅读器..."
         : phase === "failed" ? "分析失败"
         : "AI 正在分析小说内容..."}
      </p>

      <AnalysisProgress
        progress={progress}
        phase={phase}
        isRunning={isRunning}
        isPaused={isPaused}
        onPause={handlePause}
      />
    </div>
  )
}
