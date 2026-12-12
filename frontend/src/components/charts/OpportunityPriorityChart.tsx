import {
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import type { MarketingOpportunity } from "@/types/strategy";

export function OpportunityPriorityChart({ items }: { items: MarketingOpportunity[] }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 12, right: 20, bottom: 16, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis
            type="number"
            dataKey="estimated_effort_score"
            name="Estimated Effort"
            domain={[0, 100]}
            tick={{ fontSize: 11, fill: "#64748b" }}
            label={{ value: "Estimated Effort (Lower = Faster)", position: "bottom", fontSize: 11, fill: "#64748b" }}
          />
          <YAxis
            type="number"
            dataKey="business_impact_score"
            name="Business Impact"
            domain={[0, 100]}
            tick={{ fontSize: 11, fill: "#64748b" }}
            label={{ value: "Business Impact", angle: -90, position: "insideLeft", fontSize: 11, fill: "#64748b" }}
          />
          <ZAxis range={[140, 260]} />
          <Tooltip
            labelFormatter={(_, payload) =>
              (payload?.[0]?.payload as MarketingOpportunity | undefined)?.opportunity_title ?? ""
            }
            contentStyle={{ borderRadius: "10px", border: "1px solid #e2e8f0", fontSize: "12px" }}
          />
          <Scatter data={items}>
            {items.map((item) => (
              <Cell
                key={item.opportunity_title}
                fill={item.priority.startsWith("P0") ? "#4f46e5" : "#7c3aed"}
              />
            ))}
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
