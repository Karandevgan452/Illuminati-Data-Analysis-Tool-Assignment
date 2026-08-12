'use client';

import React, { useEffect, useState } from 'react';
import { Activity, Database, Sparkles, PanelLeft, PanelLeftClose } from 'lucide-react';
import { fetchHealth, fetchMetadata } from '@/lib/api';
import { SystemMetadata } from '@/types';

interface HeaderProps {
  onToggleSidebar?: () => void;
  isSidebarOpen?: boolean;
  metadata?: SystemMetadata | null;
}

export const Header: React.FC<HeaderProps> = ({
  onToggleSidebar,
  isSidebarOpen = true,
  metadata: propMetadata,
}) => {
  const [isHealthy, setIsHealthy] = useState<boolean | null>(null);
  const [metadata, setMetadata] = useState<SystemMetadata | null>(propMetadata || null);

  useEffect(() => {
    fetchHealth()
      .then((res) => setIsHealthy(res.status === 'ok'))
      .catch(() => setIsHealthy(false));

    if (!propMetadata) {
      fetchMetadata()
        .then(setMetadata)
        .catch(() => setMetadata(null));
    } else {
      setMetadata(propMetadata);
    }
  }, [propMetadata]);

  return (
    <header className="glass-panel sticky top-0 z-30 border-b border-slate-800/80 px-4 py-3 backdrop-blur-xl bg-slate-950/80">
      <div className="flex items-center justify-between">
        {/* Left Section: Sidebar Toggle & Brand */}
        <div className="flex items-center gap-3">
          {onToggleSidebar && (
            <button
              onClick={onToggleSidebar}
              className="flex items-center gap-2 rounded-xl bg-slate-900 border border-slate-800 p-2 text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
              title={isSidebarOpen ? 'Hide Executive Queries Sidebar' : 'Show Executive Queries Sidebar'}
            >
              {isSidebarOpen ? (
                <PanelLeftClose className="h-4 w-4 text-indigo-400" />
              ) : (
                <PanelLeft className="h-4 w-4 text-indigo-400" />
              )}
              <span className="text-xs font-semibold text-slate-300 hidden sm:inline">
                {isSidebarOpen ? 'Hide Queries' : 'Executive Queries'}
              </span>
            </button>
          )}

          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 shadow-md shadow-indigo-500/20">
              <Sparkles className="h-4 w-4 text-white" />
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight text-white flex items-center gap-2">
                QuickBite <span className="text-indigo-400 font-semibold text-xs px-2 py-0.5 rounded-full bg-indigo-500/10 border border-indigo-500/20">Agentic AI</span>
              </h1>
              <p className="text-[11px] text-slate-400 hidden sm:block">QSR Enterprise Insights Engine • DuckDB & Groq LLM</p>
            </div>
          </div>
        </div>

        {/* Right Section: Status & Metadata */}
        <div className="flex items-center gap-3 text-xs">
          {/* Metadata Pill */}
          {metadata && (
            <div className="hidden lg:flex items-center gap-2 rounded-xl bg-slate-900/90 px-3 py-1.5 border border-slate-800 text-slate-300">
              <Database className="h-3.5 w-3.5 text-indigo-400" />
              <span>{metadata.total_stores} Stores</span>
              <span className="text-slate-700">•</span>
              <span>{metadata.total_orders.toLocaleString()} Orders</span>
              <span className="text-slate-700">•</span>
              <span className="text-slate-400 font-mono text-[11px]">May–Jul 2026</span>
            </div>
          )}

          {/* Backend Health Badge */}
          <div className="flex items-center gap-2 rounded-xl bg-slate-900/90 px-3 py-1.5 border border-slate-800">
            <Activity className={`h-3.5 w-3.5 ${isHealthy ? 'text-emerald-400 animate-pulse' : 'text-rose-400'}`} />
            <span className="text-slate-400 font-medium hidden sm:inline">Backend:</span>
            {isHealthy === null ? (
              <span className="text-slate-500">Checking...</span>
            ) : isHealthy ? (
              <span className="text-emerald-400 font-semibold">Online</span>
            ) : (
              <span className="text-rose-400 font-semibold">Offline</span>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
