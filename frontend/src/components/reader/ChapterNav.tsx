interface Props {
  chapters: { index: number; title: string }[]
  currentIndex: number
  onChange: (index: number) => void
  onPrev: () => void
  onNext: () => void
}

export default function ChapterNav({ chapters, currentIndex, onChange, onPrev, onNext }: Props) {
  const max = Math.max(...chapters.map((c) => c.index))
  const min = Math.min(...chapters.map((c) => c.index))
  const current = chapters.find((c) => c.index === currentIndex)

  return (
    <div className="flex items-center gap-2">
      <button
        onClick={onPrev}
        disabled={currentIndex <= min}
        className="px-3 py-1.5 text-sm rounded-lg border hover:bg-gray-50 disabled:opacity-30 dark:border-gray-600"
      >
        上一章
      </button>

      <select
        value={currentIndex}
        onChange={(e) => onChange(Number(e.target.value))}
        className="px-2 py-1.5 text-sm border rounded-lg dark:bg-gray-800 dark:border-gray-600"
      >
        {chapters.map((ch) => (
          <option key={ch.index} value={ch.index}>
            {ch.title}
          </option>
        ))}
      </select>

      <button
        onClick={onNext}
        disabled={currentIndex >= max}
        className="px-3 py-1.5 text-sm rounded-lg border hover:bg-gray-50 disabled:opacity-30 dark:border-gray-600"
      >
        下一章
      </button>

      {current && (
        <span className="text-xs text-gray-400 ml-2 hidden sm:inline">
          {currentIndex} / {max}
        </span>
      )}
    </div>
  )
}
