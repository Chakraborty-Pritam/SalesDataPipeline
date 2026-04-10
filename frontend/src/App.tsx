import { Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { Dashboard } from "./pages/Dashboard";
import { PipelineMonitor } from "./pages/PipelineMonitor";
import { WarehouseExplorer } from "./pages/WarehouseExplorer";
import { Analytics } from "./pages/Analytics";
import { DataQuality } from "./pages/DataQuality";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/pipeline" element={<PipelineMonitor />} />
        <Route path="/warehouse" element={<WarehouseExplorer />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/quality" element={<DataQuality />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
