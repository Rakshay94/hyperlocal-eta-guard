import { z } from "zod";
export const MonitorResponseSchema = z.object({ total_orders: z.number(), conversion_rate_pct: z.number(), weather_source: z.string(), zones: z.array(z.object({ order_id: z.string(), zone: z.string(), eta_delta_mins: z.number(), zone_avg_eta_delta: z.number(), rain_mm: z.number(), status: z.enum(["SLA_MET", "ETA_DRIFT", "SEVERE_BREACH"]) })), latency_ms: z.number() });
export type MonitorResponse = z.infer<typeof MonitorResponseSchema>;
