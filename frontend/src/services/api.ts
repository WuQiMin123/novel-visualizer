const BASE = "/api/v1"

export async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.message || `请求失败: ${res.status}`)
  }
  return res.json()
}

export interface Novel {
  id: string
  title: string
  author?: string
  status: "pending" | "analyzing" | "ready" | "error"
  word_count: number
  chapters_count: number
  error_message?: string
  created_at: string
}

export interface Chapter {
  index: number
  title: string
  content: string
  word_count: number
}

//  novels
export async function listNovels(): Promise<Novel[]> {
  const data = await request<{ data: Novel[] }>("/novels")
  return data.data ?? []
}

export async function getNovel(id: string): Promise<Novel> {
  const data = await request<{ data: Novel }>(`/novels/${id}`)
  return data.data
}

export async function uploadNovel(file: File, onProgress?: (pct: number) => void): Promise<Novel> {
  const form = new FormData()
  form.append("file", file)

  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open("POST", `${BASE}/novels`)

    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable && onProgress) {
        onProgress(Math.round((e.loaded / e.total) * 100))
      }
    }

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(JSON.parse(xhr.responseText).data)
      } else {
        try {
          const body = JSON.parse(xhr.responseText)
          reject(new Error(body.message || "上传失败"))
        } catch {
          reject(new Error("上传失败"))
        }
      }
    }

    xhr.onerror = () => reject(new Error("网络错误"))
    xhr.send(form)
  })
}

export async function deleteNovel(id: string): Promise<void> {
  await request(`/novels/${id}`, { method: "DELETE" })
}

//  analysis
export async function startAnalysis(id: string): Promise<void> {
  await request(`/novels/${id}/analyze`, { method: "POST" })
}

export async function pauseAnalysis(id: string): Promise<void> {
  await request(`/novels/${id}/analyze/pause`, { method: "POST" })
}

export async function getAnalysisProgress(id: string): Promise<{ progress: number; phase: string }> {
  const data = await request<{ data: { progress: number; phase: string } }>(
    `/novels/${id}/analyze/progress`
  )
  return data.data
}

//  chapters
export async function listChapters(id: string): Promise<Chapter[]> {
  const data = await request<{ data: Chapter[] }>(`/novels/${id}/chapters`)
  return data.data ?? []
}

export async function getChapter(id: string, index: number): Promise<Chapter> {
  const data = await request<{ data: Chapter }>(`/novels/${id}/chapters/${index}`)
  return data.data
}

//  graph / map / timeline
export async function getGraph(
  id: string,
  scope: "full" | "chapter" = "full",
  chapterIndex?: number
) {
  const params = new URLSearchParams({ scope })
  if (chapterIndex !== undefined) params.set("chapter_index", String(chapterIndex))
  const data = await request<{ data: any }>(`/novels/${id}/graph?${params}`)
  return data.data
}

export async function getMap(
  id: string,
  scope: "full" | "chapter" = "full",
  chapterIndex?: number
) {
  const params = new URLSearchParams({ scope })
  if (chapterIndex !== undefined) params.set("chapter_index", String(chapterIndex))
  const data = await request<{ data: any }>(`/novels/${id}/map?${params}`)
  return data.data
}

export async function getTimeline(
  id: string,
  scope: "full" | "chapter" = "full",
  chapterIndex?: number
) {
  const params = new URLSearchParams({ scope })
  if (chapterIndex !== undefined) params.set("chapter_index", String(chapterIndex))
  const data = await request<{ data: any }>(`/novels/${id}/timeline?${params}`)
  return data.data
}

//  qa
export async function askQuestion(
  id: string,
  question: string,
): Promise<{ answer: string; chapters_used: string[] }> {
  const data = await request<{ data: { answer: string; chapters_used: string[] } }>(
    `/novels/${id}/qa`, { method: "POST", body: JSON.stringify({ question }) }
  )
  return data.data
}

//  export
export function getExportUrl(id: string, format: "markdown" | "json" = "markdown"): string {
  return `${BASE}/novels/${id}/export?format=${format}`
}
