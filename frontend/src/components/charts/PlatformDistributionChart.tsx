import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import type { PlatformStrategyItem } from "@/types/dashboard";

const COLORS = ["#3730a3", "#4f46e5", "#7c3aed", "#2563eb", "#0ea5e9"];

export function PlatformDistributionChart({ data }: { data: PlatformStrategyItem[] }) {
  return (
    <div className="flex flex-col items-center gap-4 sm:flex-row">
      <div className="h-56 w-full sm:w-56">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="sharePct"
              nameKey="platform"
              cx="50%"
              cy="50%"
              innerRadius={52}
              outerRadius={82}
              paddingAngle={3}
            >
              {data.map((entry, idx) => (
                <Cell key={entry.platform} fill={COLORS[idx % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(value) => [`${value}%`, "Channel Share"]}
              contentStyle={{
                borderRadius: "10px",
                border: "1px solid #e2e8f0",
                fontSize: "12px",
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="w-full flex-1 space-y-2">
        {data.map((item, idx) => (
          <div key={item.platform} className="flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: COLORS[idx % COLORS.length] }}
              />
              <span className="font-medium text-slate-700">{item.platform}</span>
            </div>
            <span className="font-semibold text-slate-900">{item.sharePct}%</span>
          </div>
        ))}
      </div>
    </div>
  );
}
