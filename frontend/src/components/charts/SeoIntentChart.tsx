import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

const COLORS = ["#4f46e5", "#7c3aed", "#2563eb", "#0ea5e9"];

export function SeoIntentChart({ intents }: { intents: { intent: string; count: number }[] }) {
  return (
    <div className="flex flex-col items-center gap-4 sm:flex-row">
      <div className="h-52 w-full sm:w-52">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={intents}
              dataKey="count"
              nameKey="intent"
              cx="50%"
              cy="50%"
              innerRadius={48}
              outerRadius={76}
              paddingAngle={3}
            >
              {intents.map((entry, idx) => (
                <Cell key={entry.intent} fill={COLORS[idx % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={{ borderRadius: "10px", border: "1px solid #e2e8f0", fontSize: "12px" }} />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="w-full flex-1 space-y-2">
        {intents.map((item, idx) => (
          <div key={item.intent} className="flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: COLORS[idx % COLORS.length] }} />
              <span className="font-medium text-slate-700">{item.intent}</span>
            </div>
            <span className="font-semibold text-slate-900">{item.count} keywords</span>
          </div>
        ))}
      </div>
    </div>
  );
}
