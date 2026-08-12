'use client';

import React from 'react';
import { ArrowDownRight, ArrowUpRight, Store, Package, MapPin, AlertTriangle, Calendar, Award } from 'lucide-react';

interface DataTableProps {
  toolResults: Record<string, any>;
}

export const DataTable: React.FC<DataTableProps> = ({ toolResults }) => {
  const storeRankings = toolResults['get_store_rankings'];
  const skuData = toolResults['get_top_skus'];
  const cityData = toolResults['get_city_revenue_trends'];
  const decliningData = toolResults['find_consistently_declining_stores'];
  const channelData = toolResults['get_channel_performance'];
  const weekendData = toolResults['get_weekend_weekday_performance'];
  const festiveData = toolResults['get_festive_performance'];
  const monthlyData = toolResults['get_last_3_month_metrics'];

  return (
    <div className="space-y-6 mb-6">
      {/* 1. Consistently Declining Stores Table (Q8) */}
      {decliningData && decliningData.declining_stores && (
        <div className="glass-card rounded-2xl border border-rose-500/20 bg-slate-900/80 p-5 overflow-hidden">
          <div className="flex items-center gap-2 mb-4">
            <div className="p-2 rounded-lg bg-rose-500/10 text-rose-400">
              <AlertTriangle className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">Consistently Declining Stores (May → July 2026)</h3>
              <p className="text-xs text-slate-400">Stores exhibiting strict monotonic revenue decline (May &gt; June &gt; July)</p>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/60 uppercase tracking-wider text-[11px] text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2.5 px-3">Store ID</th>
                  <th className="py-2.5 px-3">Store Name</th>
                  <th className="py-2.5 px-3">City</th>
                  <th className="py-2.5 px-3 text-right">May Rev</th>
                  <th className="py-2.5 px-3 text-right">June Rev</th>
                  <th className="py-2.5 px-3 text-right">July Rev</th>
                  <th className="py-2.5 px-3 text-right">3-Month Change</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {decliningData.declining_stores.map((s: any) => (
                  <tr key={s.store_id} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-2.5 px-3 font-mono font-semibold text-rose-400">{s.store_id}</td>
                    <td className="py-2.5 px-3 text-slate-200">{s.store_name}</td>
                    <td className="py-2.5 px-3 text-slate-400">{s.city}</td>
                    <td className="py-2.5 px-3 text-right font-mono">₹{s.may_revenue.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono">₹{s.june_revenue.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono">₹{s.july_revenue.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono font-bold text-rose-400 flex items-center justify-end gap-1">
                      <ArrowDownRight className="h-3.5 w-3.5" />
                      {s.pct_change.toFixed(2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 2. Festive Period Performance Table (Q7) */}
      {festiveData && (
        <div className="glass-card rounded-2xl border border-purple-500/20 bg-slate-900/80 p-5 overflow-hidden">
          <div className="flex items-center gap-2 mb-4">
            <div className="p-2 rounded-lg bg-purple-500/10 text-purple-400">
              <Calendar className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">Festive Period Performance Breakdown</h3>
              <p className="text-xs text-slate-400">Comparison across Normal, Pujo, Diwali, and New Year operating periods</p>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/60 uppercase tracking-wider text-[11px] text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2.5 px-3">Festive Period</th>
                  <th className="py-2.5 px-3 text-right">Total Revenue</th>
                  <th className="py-2.5 px-3 text-right">Total Orders</th>
                  <th className="py-2.5 px-3 text-right">AOV</th>
                  <th className="py-2.5 px-3 text-right">Total Days</th>
                  <th className="py-2.5 px-3 text-right">Daily Avg Revenue</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {festiveData.festive_periods?.map((f: any) => (
                  <tr key={f.festive_period} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-2.5 px-3 font-semibold text-purple-300">{f.festive_period}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-emerald-400">₹{f.revenue.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono">{f.orders.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-slate-400">₹{f.aov.toFixed(2)}</td>
                    <td className="py-2.5 px-3 text-right font-mono">{f.total_days}</td>
                    <td className="py-2.5 px-3 text-right font-mono font-bold text-indigo-400">₹{f.avg_daily_revenue.toLocaleString('en-IN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 3. Weekend vs Weekday Performance Table (Q6) */}
      {weekendData && (
        <div className="glass-card rounded-2xl border border-blue-500/20 bg-slate-900/80 p-5 overflow-hidden">
          <div className="flex items-center gap-2 mb-4">
            <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400">
              <Calendar className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">Weekend vs. Weekday Performance</h3>
              <p className="text-xs text-slate-400">Aggregate and normalized per-day performance comparison</p>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/60 uppercase tracking-wider text-[11px] text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2.5 px-3">Day Type</th>
                  <th className="py-2.5 px-3 text-right">Total Revenue</th>
                  <th className="py-2.5 px-3 text-right">Total Orders</th>
                  <th className="py-2.5 px-3 text-right">AOV</th>
                  <th className="py-2.5 px-3 text-right">Total Days</th>
                  <th className="py-2.5 px-3 text-right">Avg Daily Revenue</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {[weekendData.weekday, weekendData.weekend].map((d: any) => (
                  <tr key={d.day_type} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-2.5 px-3 font-semibold text-blue-300">{d.day_type}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-emerald-400">₹{d.revenue.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono">{d.orders.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-slate-400">₹{d.aov.toFixed(2)}</td>
                    <td className="py-2.5 px-3 text-right font-mono">{d.total_days}</td>
                    <td className="py-2.5 px-3 text-right font-mono font-bold text-indigo-400">₹{d.avg_daily_revenue.toLocaleString('en-IN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 4. City Revenue Trends Table (Q5) */}
      {cityData && cityData.cities && (
        <div className="glass-card rounded-2xl border border-cyan-500/20 bg-slate-900/80 p-5 overflow-hidden">
          <div className="flex items-center gap-2 mb-4">
            <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400">
              <MapPin className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">City Revenue Trends (May → July 2026)</h3>
              <p className="text-xs text-slate-400">Revenue change and trajectory classification per city</p>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/60 uppercase tracking-wider text-[11px] text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2.5 px-3">City</th>
                  <th className="py-2.5 px-3 text-right">May Revenue</th>
                  <th className="py-2.5 px-3 text-right">July Revenue</th>
                  <th className="py-2.5 px-3 text-right">Change %</th>
                  <th className="py-2.5 px-3 text-center">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {cityData.cities.map((c: any) => (
                  <tr key={c.city} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-2.5 px-3 font-semibold text-slate-200">{c.city}</td>
                    <td className="py-2.5 px-3 text-right font-mono">₹{c.may_revenue.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 px-3 text-right font-mono">₹{c.july_revenue.toLocaleString('en-IN')}</td>
                    <td className={`py-2.5 px-3 text-right font-mono font-bold ${c.is_declining ? 'text-rose-400' : 'text-emerald-400'}`}>
                      {c.pct_change > 0 ? `+${c.pct_change.toFixed(2)}%` : `${c.pct_change.toFixed(2)}%`}
                    </td>
                    <td className="py-2.5 px-3 text-center">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${c.is_declining ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'}`}>
                        {c.is_declining ? 'Declining' : 'Growing'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 5. Store Rankings Tables (Q2) */}
      {storeRankings && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
            <div className="flex items-center gap-2 mb-3">
              <Store className="h-4 w-4 text-emerald-400" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">Top 5 Stores by Revenue</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-800 text-[10px] text-slate-400 uppercase">
                  <tr>
                    <th className="py-2 px-2">Store</th>
                    <th className="py-2 px-2">City</th>
                    <th className="py-2 px-2 text-right">Revenue</th>
                    <th className="py-2 px-2 text-right">AOV</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {storeRankings.top_stores?.map((s: any) => (
                    <tr key={s.store_id} className="hover:bg-slate-800/30">
                      <td className="py-2 px-2 font-mono font-medium text-emerald-400">{s.store_id}</td>
                      <td className="py-2 px-2 text-slate-300">{s.city}</td>
                      <td className="py-2 px-2 text-right font-mono font-semibold text-slate-200">₹{s.revenue.toLocaleString('en-IN')}</td>
                      <td className="py-2 px-2 text-right font-mono text-slate-400">₹{s.aov.toFixed(0)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
            <div className="flex items-center gap-2 mb-3">
              <Store className="h-4 w-4 text-rose-400" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">Bottom 5 Stores by Revenue</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-800 text-[10px] text-slate-400 uppercase">
                  <tr>
                    <th className="py-2 px-2">Store</th>
                    <th className="py-2 px-2">City</th>
                    <th className="py-2 px-2 text-right">Revenue</th>
                    <th className="py-2 px-2 text-right">AOV</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {storeRankings.bottom_stores?.map((s: any) => (
                    <tr key={s.store_id} className="hover:bg-slate-800/30">
                      <td className="py-2 px-2 font-mono font-medium text-rose-400">{s.store_id}</td>
                      <td className="py-2 px-2 text-slate-300">{s.city}</td>
                      <td className="py-2 px-2 text-right font-mono font-semibold text-slate-200">₹{s.revenue.toLocaleString('en-IN')}</td>
                      <td className="py-2 px-2 text-right font-mono text-slate-400">₹{s.aov.toFixed(0)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* 6. SKU Rankings Tables (Q4) */}
      {skuData && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
            <div className="flex items-center gap-2 mb-3">
              <Package className="h-4 w-4 text-amber-400" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">Top 5 SKUs by Quantity Sold</h3>
            </div>
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-800 text-[10px] text-slate-400 uppercase">
                <tr>
                  <th className="py-2 px-2">SKU ID</th>
                  <th className="py-2 px-2">Product Name</th>
                  <th className="py-2 px-2 text-right">Qty Sold</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/50">
                {skuData.top_by_quantity?.map((item: any) => (
                  <tr key={item.sku_id} className="hover:bg-slate-800/30">
                    <td className="py-2 px-2 font-mono text-amber-400 font-medium">{item.sku_id}</td>
                    <td className="py-2 px-2 text-slate-200">{item.sku_name}</td>
                    <td className="py-2 px-2 text-right font-mono font-bold text-white">{item.quantity.toLocaleString('en-IN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
            <div className="flex items-center gap-2 mb-3">
              <Package className="h-4 w-4 text-emerald-400" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">Top 5 SKUs by Net Revenue</h3>
            </div>
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-800 text-[10px] text-slate-400 uppercase">
                <tr>
                  <th className="py-2 px-2">SKU ID</th>
                  <th className="py-2 px-2">Product Name</th>
                  <th className="py-2 px-2 text-right">Revenue</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/50">
                {skuData.top_by_revenue?.map((item: any) => (
                  <tr key={item.sku_id} className="hover:bg-slate-800/30">
                    <td className="py-2 px-2 font-mono text-emerald-400 font-medium">{item.sku_id}</td>
                    <td className="py-2 px-2 text-slate-200">{item.sku_name}</td>
                    <td className="py-2 px-2 text-right font-mono font-bold text-white">₹{item.revenue.toLocaleString('en-IN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 7. Sales Channel Table (Q3) */}
      {channelData && (
        <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
          <div className="flex items-center gap-2 mb-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">Sales Channel Breakdown</h3>
          </div>
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-[10px] text-slate-400 uppercase">
              <tr>
                <th className="py-2 px-2">Channel</th>
                <th className="py-2 px-2 text-right">Revenue</th>
                <th className="py-2 px-2 text-right">Orders</th>
                <th className="py-2 px-2 text-right">AOV</th>
                <th className="py-2 px-2 text-right">Revenue Share</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {channelData.channels?.map((c: any) => (
                <tr key={c.channel} className="hover:bg-slate-800/30">
                  <td className="py-2 px-2 font-semibold text-slate-200">{c.channel}</td>
                  <td className="py-2 px-2 text-right font-mono text-emerald-400">₹{c.revenue.toLocaleString('en-IN')}</td>
                  <td className="py-2 px-2 text-right font-mono text-slate-300">{c.orders.toLocaleString('en-IN')}</td>
                  <td className="py-2 px-2 text-right font-mono text-slate-400">₹{c.aov.toFixed(2)}</td>
                  <td className="py-2 px-2 text-right font-mono font-bold text-indigo-400">{c.revenue_share_pct}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* 8. Monthly Breakdown Table (Q1) */}
      {monthlyData && monthlyData.monthly_breakdown && (
        <div className="glass-card rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
          <div className="flex items-center gap-2 mb-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">Monthly Breakdown (May–Jul 2026)</h3>
          </div>
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-[10px] text-slate-400 uppercase">
              <tr>
                <th className="py-2 px-2">Month</th>
                <th className="py-2 px-2 text-right">Revenue</th>
                <th className="py-2 px-2 text-right">Orders</th>
                <th className="py-2 px-2 text-right">AOV</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {monthlyData.monthly_breakdown.map((m: any) => (
                <tr key={m.month} className="hover:bg-slate-800/30">
                  <td className="py-2 px-2 font-mono text-indigo-300 font-medium">{m.month}</td>
                  <td className="py-2 px-2 text-right font-mono text-emerald-400">₹{m.revenue.toLocaleString('en-IN')}</td>
                  <td className="py-2 px-2 text-right font-mono text-slate-300">{m.orders.toLocaleString('en-IN')}</td>
                  <td className="py-2 px-2 text-right font-mono text-slate-400">₹{m.aov.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
