import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { SeoKeywordEntry } from "@/types/dashboard";

export function SeoOpportunityChart({ keywords }: { keywords: SeoKeywordEntry[] }) {
  const chartData = keywords.slice(0, 6).map((kw) => ({
    name: kw.keyword.length > 18 ? `${kw.keyword.slice(0, 18)}…` : kw.keyword,
    priority: kw.priorityScore,
    difficulty: kw.estimatedDifficulty,
  }));

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false} />
          <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false} />
          <Tooltip
            contentStyle={{
              borderRadius: "10px",
              border: "1px solid #e2e8f0",
              fontSize: "12px",
            }}
          />
          <Bar dataKey="priority" name="Priority Score" fill="#4f46e5" radius={[4, 4, 0, 0]} />
          <Bar dataKey="difficulty" name="Est. Difficulty" fill="#cbd5e1" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
