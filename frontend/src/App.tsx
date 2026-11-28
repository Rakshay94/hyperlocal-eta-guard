import { useEffect, useState } from "react";
import { MonitorResponse, MonitorResponseSchema } from "./schemas";
export function App() {
  const [data, setData] = useState<MonitorResponse | null>(null);
  useEffect(() => { fetch("/api/sample").then((r) => r.json()).then((j) => setData(MonitorResponseSchema.parse(j))); }, []);
  return (<main style={{ maxWidth: 960, margin: "0 auto", padding: 24 }}><h1>Hyperlocal ETA Guard — Funnel & SLA Monitor</h1>{data && <pre>{JSON.stringify(data, null, 2)}</pre>}</main>);
}
