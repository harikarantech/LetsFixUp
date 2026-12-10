import React from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AnalyticsOverview } from "../../types";
import { Card } from "../ui/Card";

export const AnalyticsCharts: React.FC<{ data: AnalyticsOverview }> = ({ data }) => (
  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
    <Card className="p-5">
      <h3 className="text-sm font-semibold text-slate-900 mb-4">7-Day Submission vs. Resolution Trend</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data.daily_trend}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="date" tick={{ fontSize: 11 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
            <Tooltip />
            <Area type="monotone" dataKey="submitted" stroke="#1d4ed8" fill="#dbeafe" name="Submitted" />
            <Area type="monotone" dataKey="resolved" stroke="#059669" fill="#d1fae5" name="Resolved" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Card>

    <Card className="p-5">
      <h3 className="text-sm font-semibold text-slate-900 mb-4">Reports by Issue Category</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data.by_category}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="category" tick={{ fontSize: 10 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
            <Tooltip />
            <Bar dataKey="count" fill="#1e40af" radius={[6, 6, 0, 0]} name="Reports" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  </div>
);
