import { createBrowserRouter, Navigate } from "react-router-dom"
import AppLayout from "./components/layout/AppLayout"
import Bookshelf from "./pages/Bookshelf"
import Reader from "./pages/Reader"
import MapView from "./pages/MapView"
import TimelineView from "./pages/TimelineView"
import GraphView from "./pages/GraphView"
import Encyclopedia from "./pages/Encyclopedia"
import QA from "./pages/QA"
import Analysis from "./pages/Analysis"
import NotFound from "./pages/NotFound"

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      { index: true, element: <Navigate to="/bookshelf" replace /> },
      { path: "bookshelf", element: <Bookshelf /> },
      { path: "reader/:novelId", element: <Reader /> },
      { path: "map/:novelId", element: <MapView /> },
      { path: "timeline/:novelId", element: <TimelineView /> },
      { path: "graph/:novelId", element: <GraphView /> },
      { path: "encyclopedia/:novelId", element: <Encyclopedia /> },
      { path: "qa/:novelId", element: <QA /> },
      { path: "analysis/:novelId", element: <Analysis /> },
      { path: "*", element: <NotFound /> },
    ],
  },
])
