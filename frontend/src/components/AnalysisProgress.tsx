interface Props {
  progress: number
  phase: string
  message?: string
  isRunning: boolean
  isPaused: boolean
  onPause?: () => void
  onResume?: () => void
  onCancel?: () => void
}

const PHASE_LABELS: Record<string, string> = {
  idle: "等待中",
  chunking: "章节切分",
  prescanning: "实体预扫描",
  extracting: "LLM 提取",
  aggregating: "跨章聚合",
  validating: "数据校验",
  completed: "分析完成",
  failed: "分析失败",
  paused: "已暂停",
}

export default function AnalysisProgress({
  progress, phase, message, isRunning, isPaused,
  onPause, onResume, onCancel,
}: Props) {
  const pct = Math.round(progress)

  return (
    <div className="bg-white dark:bg-gray-800 border rounded-xl p-6 max-w-md">
      {/* 阶段名称 */}
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm font-medium">
          {PHASE_LABELS[phase] || phase}
        </span>
        <span className="text-sm text-gray-500">{pct}%</span>
      </div>

      {/* 进度条 */}
      <div className="w-full bg-gray-200 rounded-full h-2.5 mb-2 dark:bg-gray-700">
        <div
          className={`h-2.5 rounded-full transition-all duration-300 ${
            phase === "failed" ? "bg-red-500"
            : phase === "completed" ? "bg-green-500"
            : "bg-blue-500"
          }`}
          style={{ width: `${pct}%` }}
        />
      </div>

      {/* 消息 */}
      {message && (
        <p className="text-xs text-gray-500 mb-3">{message}</p>
      )}

      {/* 操作按钮 */}
      {(onPause || onResume || onCancel) && (
        <div className="flex gap-2 mt-3">
          {isRunning && !isPaused && onPause && (
            <button onClick={onPause}
              className="px-3 py-1.5 text-xs rounded-lg border hover:bg-gray-50 dark:border-gray-600">
              暂停
            </button>
          )}
          {isPaused && onResume && (
            <button onClick={onResume}
              className="px-3 py-1.5 text-xs rounded-lg bg-blue-500 text-white hover:bg-blue-600">
              恢复
            </button>
          )}
          {isRunning && onCancel && (
            <button onClick={onCancel}
              className="px-3 py-1.5 text-xs rounded-lg border border-red-300 text-red-600 hover:bg-red-50">
              取消
            </button>
          )}
        </div>
      )}
    </div>
  )
}
