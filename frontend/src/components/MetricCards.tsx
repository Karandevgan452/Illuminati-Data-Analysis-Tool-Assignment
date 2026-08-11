'use client';

import React from 'react';
import { DollarSign, ShoppingCart, TrendingUp, CreditCard } from 'lucide-react';

interface MetricCardsProps {
  toolResults: Record<string, any>;
}

export const MetricCards: React.FC<MetricCardsProps> = ({ toolResults }) => {
  // Extract overall metrics if available
  const overall = toolResults['get_last_3_month_metrics'];
  const channelData = toolResults['get_channel_performance'];

  if (!overall && !channelData) return null;

  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
      {overall && (
        <>
          {/* Revenue Card */}
          <div className="glass-card rounded-2xl p-4 border border-slate-800 bg-slate-900/60 shadow-xl">
            <div className="flex items-center justify-between text-slate-400 mb-2">
              <span className="text-xs font-semibold tracking-wider uppercase">3-Month Revenue</span>
              <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400">
                <DollarSign className="h-4 w-4" />
              </div>
            </div>
            <div className="text-2xl font-bold text-white tracking-tight">
              ₹{overall.total_revenue?.toLocaleString('en-IN', { maximumFractionDigits: 2 })}
            </div>
            <div className="mt-1 text-xs text-slate-400">
              Period: <span className="text-slate-300 font-mono">{overall.period_start} to {overall.period_end}</span>
            </div>
          </div>

          {/* Orders Card */}
          <div className="glass-card rounded-2xl p-4 border border-slate-800 bg-slate-900/60 shadow-xl">
            <div className="flex items-center justify-between text-slate-400 mb-2">
              <span className="text-xs font-semibold tracking-wider uppercase">Total Orders</span>
              <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-400">
                <ShoppingCart className="h-4 w-4" />
              </div>
            </div>
            <div className="text-2xl font-bold text-white tracking-tight">
              {overall.total_orders?.toLocaleString('en-IN')}
            </div>
            <div className="mt-1 text-xs text-slate-400">
              Unique billed transactions
            </div>
          </div>

          {/* AOV Card */}
          <div className="glass-card rounded-2xl p-4 border border-slate-800 bg-slate-900/60 shadow-xl">
            <div className="flex items-center justify-between text-slate-400 mb-2">
              <span className="text-xs font-semibold tracking-wider uppercase">Average Order Value</span>
              <div className="p-2 rounded-lg bg-violet-500/10 text-violet-400">
                <CreditCard className="h-4 w-4" />
              </div>
            </div>
            <div className="text-2xl font-bold text-white tracking-tight">
              ₹{overall.avg_order_value?.toFixed(2)}
            </div>
            <div className="mt-1 text-xs text-slate-400">
              Net revenue per order
            </div>
          </div>
        </>
      )}

      {channelData && !overall && (
        <>
          <div className="glass-card rounded-2xl p-4 border border-slate-800 bg-slate-900/60 shadow-xl">
            <div className="flex items-center justify-between text-slate-400 mb-2">
              <span className="text-xs font-semibold tracking-wider uppercase">Channel Total Revenue</span>
              <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400">
                <DollarSign className="h-4 w-4" />
              </div>
            </div>
            <div className="text-2xl font-bold text-white tracking-tight">
              ₹{channelData.total_revenue?.toLocaleString('en-IN', { maximumFractionDigits: 2 })}
            </div>
          </div>

          <div className="glass-card rounded-2xl p-4 border border-slate-800 bg-slate-900/60 shadow-xl">
            <div className="flex items-center justify-between text-slate-400 mb-2">
              <span className="text-xs font-semibold tracking-wider uppercase">Channel Total Orders</span>
              <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-400">
                <ShoppingCart className="h-4 w-4" />
              </div>
            </div>
            <div className="text-2xl font-bold text-white tracking-tight">
              {channelData.total_orders?.toLocaleString('en-IN')}
            </div>
          </div>
        </>
      )}
    </div>
  );
};
