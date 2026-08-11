'use client';

import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

interface AnalyticsChartsProps {
  toolResults: Record<string, any>;
}

const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#06b6d4'];

export const AnalyticsCharts: React.FC<AnalyticsChartsProps> = ({ toolResults }) => {
  const overall = toolResults['get_last_3_month_metrics'];
  const channelData = toolResults['get_channel_performance'];
  const weekendData = toolResults['get_weekend_weekday_performance'];
  const festiveData = toolResults['get_festive_performance'];
  const cityData = toolResults['get_city_revenue_trends'];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
      {/* 1. Monthly Revenue Trend Bar Chart (Q1) */}
      {overall?.monthly_breakdown && (
        <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 mb-4">
            Monthly Revenue Trend (May–Jul 2026)
          </h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={overall.monthly_breakdown} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                <XAxis dataKey="month" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} tickFormatter={(val) => `₹${(val / 100000).toFixed(1)}L`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  formatter={(val: any) => [`₹${Number(val).toLocaleString('en-IN')}`, 'Revenue']}
                />
                <Bar dataKey="revenue" fill="#6366f1" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* 2. Sales Channel Share Donut Chart (Q3) */}
      {channelData?.channels && (
        <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 mb-4">
            Sales Channel Revenue Share
          </h3>
          <div className="h-64 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={channelData.channels}
                  dataKey="revenue"
                  nameKey="channel"
                  cx="50%"
                  cy="50%"
                  innerRadius={55}
                  outerRadius={80}
                  paddingAngle={4}
                  label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
                >
                  {channelData.channels.map((entry: any, index: number) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  formatter={(val: any) => [`₹${Number(val).toLocaleString('en-IN')}`, 'Revenue']}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* 3. Festive Period Daily Revenue Bar Chart (Q7) */}
      {festiveData?.festive_periods && (
        <div className="glass-card rounded-2xl border border-purple-500/20 bg-slate-900/80 p-4">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 mb-4">
            Festive Period Daily Revenue Comparison
          </h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={festiveData.festive_periods} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                <XAxis dataKey="festive_period" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} tickFormatter={(val) => `₹${(val / 1000).toFixed(0)}k`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  formatter={(val: any) => [`₹${Number(val).toLocaleString('en-IN')}`, 'Avg Daily Revenue']}
                />
                <Bar dataKey="avg_daily_revenue" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* 4. Weekend vs Weekday Daily Revenue Bar Chart (Q6) */}
      {weekendData && (
        <div className="glass-card rounded-2xl border border-blue-500/20 bg-slate-900/80 p-4">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 mb-4">
            Weekend vs. Weekday Daily Revenue Avg
          </h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={[weekendData.weekday, weekendData.weekend]} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                <XAxis dataKey="day_type" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} tickFormatter={(val) => `₹${(val / 1000).toFixed(0)}k`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  formatter={(val: any) => [`₹${Number(val).toLocaleString('en-IN')}`, 'Avg Daily Revenue']}
                />
                <Bar dataKey="avg_daily_revenue" fill="#3b82f6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* 5. City Revenue Trends Bar Chart (Q5) */}
      {cityData?.cities && (
        <div className="glass-card rounded-2xl border border-cyan-500/20 bg-slate-900/80 p-4 col-span-1 md:col-span-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 mb-4">
            May vs. July Revenue by City
          </h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={cityData.cities} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                <XAxis dataKey="city" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} tickFormatter={(val) => `₹${(val / 1000).toFixed(0)}k`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  formatter={(val: any) => [`₹${Number(val).toLocaleString('en-IN')}`, 'Revenue']}
                />
                <Bar dataKey="may_revenue" fill="#06b6d4" name="May Revenue" radius={[4, 4, 0, 0]} />
                <Bar dataKey="july_revenue" fill="#3b82f6" name="July Revenue" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};
