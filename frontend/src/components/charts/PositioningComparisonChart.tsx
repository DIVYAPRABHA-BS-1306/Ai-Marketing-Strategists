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
import type { PositioningPoint } from "@/types/competitor";

export function PositioningComparisonChart({ points }: { points: PositioningPoint[] }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 12, right: 20, bottom: 16, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis
            type="number"
            dataKey="price_tier_score"
            name="Price / Tier"
            domain={[0, 100]}
            tick={{ fontSize: 11, fill: "#64748b" }}
            label={{ value: "Price Tier (0=Budget, 100=Enterprise)", position: "bottom", fontSize: 11, fill: "#64748b" }}
          />
          <YAxis
            type="number"
            dataKey="feature_depth_score"
            name="Capability Depth"
            domain={[0, 100]}
            tick={{ fontSize: 11, fill: "#64748b" }}
            label={{ value: "Capability Depth", angle: -90, position: "insideLeft", fontSize: 11, fill: "#64748b" }}
          />
          <ZAxis type="number" dataKey="threat_score" range={[120, 320]} />
          <Tooltip
            cursor={{ strokeDasharray: "3 3" }}
            formatter={(val, name) => [val, String(name)]}
            labelFormatter={(_, payload) =>
              (payload?.[0]?.payload as PositioningPoint | undefined)?.name ?? ""
            }
            contentStyle={{
              borderRadius: "10px",
              border: "1px solid #e2e8f0",
              fontSize: "12px",
            }}
          />
          <Scatter data={points} name="Positioning">
            {points.map((pt) => (
              <Cell
                key={pt.name}
                fill={pt.role === "primary_business" ? "#4f46e5" : "#7c3aed"}
              />
            ))}
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
