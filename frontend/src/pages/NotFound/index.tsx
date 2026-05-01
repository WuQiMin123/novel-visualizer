import { useLocation } from "react-router-dom"

export default function NotFound() {
  const location = useLocation()
  return (
    <div className="p-6 flex flex-col items-center justify-center h-full">
      <h1 className="text-4xl font-bold text-gray-300">404</h1>
      <p className="text-gray-500 mt-2">页面不存在: {location.pathname}</p>
    </div>
  )
}
