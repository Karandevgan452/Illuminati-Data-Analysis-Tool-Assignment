'use client';

import React, { useState } from 'react';
import { Terminal, ChevronDown, ChevronUp, Code, CheckCircle2 } from 'lucide-react';
import { AgentTraceStep } from '@/types';

interface DeveloperTraceProps {
  requestId: string;
  intent?: string | null;
  selectedTools?: string[];
  trace?: AgentTraceStep[];
}

export const DeveloperTraceModal: React.FC<DeveloperTraceProps> = ({
  requestId,
  intent,
  selectedTools,
  trace,
}) => {
  const [isOpen, setIsOpen] = useState<boolean>(false);

  if (!trace || trace.length === 0) return null;

  return (
    <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/80 overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between px-4 py-2.5 text-xs font-mono text-slate-400 hover:text-slate-200 hover:bg-slate-900/50 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Terminal className="h-3.5 w-3.5 text-indigo-400" />
          <span>Developer Trace</span>
          <span className="rounded bg-indigo-500/10 px-2 py-0.5 text-[10px] text-indigo-400 border border-indigo-500/20 font-semibold">
            {requestId}
          </span>
          {intent && (
            <span className="rounded bg-slate-800 px-2 py-0.5 text-[10px] text-slate-300">
              Intent: {intent}
            </span>
          )}
        </div>
        {isOpen ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
      </button>

      {isOpen && (
        <div className="p-4 border-t border-slate-800/80 bg-slate-950 text-xs font-mono space-y-3">
          {/* Selected Tools */}
          {selectedTools && selectedTools.length > 0 && (
            <div>
              <span className="text-slate-500 block mb-1 text-[11px] uppercase tracking-wider">Executed Tools:</span>
              <div className="flex flex-wrap gap-1.5">
                {selectedTools.map((tool) => (
                  <span key={tool} className="rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2 py-0.5 text-[11px]">
                    {tool}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Trace Steps Timeline */}
          <div>
            <span className="text-slate-500 block mb-2 text-[11px] uppercase tracking-wider">Agent Execution Log:</span>
            <div className="space-y-2 border-l border-slate-800 pl-3">
              {trace.map((step, idx) => (
                <div key={idx} className="relative group">
                  <div className="flex items-center gap-2 text-slate-300">
                    <CheckCircle2 className="h-3 w-3 text-indigo-400 shrink-0" />
                    <span className="font-semibold text-indigo-300">[{step.agent}]</span>
                    <span className="text-slate-400">{step.action}</span>
                    {step.tool && <span className="text-emerald-400">({step.tool})</span>}
                  </div>
                  {step.output_summary && (
                    <div className="text-[11px] text-slate-400 ml-5 mt-0.5">
                      ↳ {step.output_summary}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
