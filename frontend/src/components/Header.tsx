'use client';

import React, { useEffect, useState } from 'react';
import { Activity, Database, Sparkles } from 'lucide-react';
import { fetchHealth, fetchMetadata } from '@/lib/api';
import { SystemMetadata } from '@/types';

export const Header: React.FC = () => {
  const [isHealthy, setIsHealthy] = useState<boolean | null>(null);
  const [metadata, setMetadata] = useState<SystemMetadata | null>(null);

  useEffect(() => {
    fetchHealth()
      .then((res) => setIsHealthy(res.status === 'ok'))
      .catch(() => setIsHealthy(false));

    fetchMetadata()
      .then(setMetadata)
      .catch(() => setMetadata(null));
  }, []);

  return (
    <header className="glass-panel sticky top-0 z-50 border-b border-slate-800 px-6 py-4 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between">
        {/* Brand Title */}
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 shadow-lg shadow-indigo-500/20">
            <Sparkles className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
              QuickBite <span className="text-indigo-400 font-semibold text-sm px-2 py-0.5 rounded-full bg-indigo-500/10 border border-indigo-500/20">Agentic AI</span>
            </h1>
            <p className="text-xs text-slate-400">QSR Enterprise Insights Engine • DuckDB & Groq LLM</p>
          </div>
        </div>

        {/* Status Indicators */}
        <div className="flex items-center gap-4 text-xs">
          {/* Metadata Pill */}
          {metadata && (
            <div className="hidden md:flex items-center gap-2 rounded-lg bg-slate-900/80 px-3 py-1.5 border border-slate-800 text-slate-300">
              <Database className="h-3.5 w-3.5 text-indigo-400" />
              <span>{metadata.total_stores} Stores</span>
              <span className="text-slate-600">•</span>
              <span>{metadata.total_orders.toLocaleString()} Orders</span>
              <span className="text-slate-600">•</span>
              <span className="text-slate-400 font-mono text-[11px]">May–Jul 2026</span>
            </div>
          )}

          {/* Backend Health Badge */}
          <div className="flex items-center gap-2 rounded-lg bg-slate-900/80 px-3 py-1.5 border border-slate-800">
            <Activity className={`h-3.5 w-3.5 ${isHealthy ? 'text-emerald-400 animate-pulse' : 'text-rose-400'}`} />
            <span className="text-slate-300 font-medium">Backend:</span>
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
