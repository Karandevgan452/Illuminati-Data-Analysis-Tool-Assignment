'use client';

import React, { useState } from 'react';
import { Terminal, ChevronDown, ChevronUp, CheckCircle2, Sparkles, Zap, Database, Cpu, Layers } from 'lucide-react';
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

  // Compute layer execution statistics
  const llmStepsCount = trace.filter((s) => s.execution_type === 'llm').length;
  const deterministicStepsCount = trace.filter((s) => s.execution_type === 'deterministic' || !s.execution_type).length;

  return (
    <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/80 overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between px-4 py-2.5 text-xs font-mono text-slate-400 hover:text-slate-200 hover:bg-slate-900/50 transition-colors"
      >
        <div className="flex flex-wrap items-center gap-2">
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
          {llmStepsCount > 0 ? (
            <span className="flex items-center gap-1 rounded bg-purple-500/10 text-purple-400 border border-purple-500/20 px-2 py-0.5 text-[10px]">
              <Sparkles className="h-2.5 w-2.5" />
              Hybrid (LLM + Deterministic)
            </span>
          ) : (
            <span className="flex items-center gap-1 rounded bg-amber-500/10 text-amber-400 border border-amber-500/20 px-2 py-0.5 text-[10px]">
              <Zap className="h-2.5 w-2.5" />
              100% Deterministic
            </span>
          )}
        </div>
        {isOpen ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
      </button>

      {isOpen && (
        <div className="p-4 border-t border-slate-800/80 bg-slate-950 text-xs font-mono space-y-4">
          {/* Layer Summary Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 p-2.5 rounded-lg bg-slate-900/60 border border-slate-800/60">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-purple-400 shrink-0" />
              <div className="text-[11px]">
                <span className="text-slate-400 font-semibold">LLM Calls: </span>
                <span className={llmStepsCount > 0 ? 'text-purple-300 font-bold' : 'text-slate-500'}>
                  {llmStepsCount} {llmStepsCount === 1 ? 'call' : 'calls'}
                </span>
                {llmStepsCount > 0 && (
                  <span className="text-slate-500 text-[10px] ml-1">
                    ({trace.find((s) => s.execution_type === 'llm')?.model || 'Groq'})
                  </span>
                )}
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Zap className="h-4 w-4 text-amber-400 shrink-0" />
              <div className="text-[11px]">
                <span className="text-slate-400 font-semibold">Deterministic Layers: </span>
                <span className="text-amber-300 font-bold">
                  {deterministicStepsCount} {deterministicStepsCount === 1 ? 'step' : 'steps'}
                </span>
                <span className="text-slate-500 text-[10px] ml-1">(DuckDB SQL / Rules)</span>
              </div>
            </div>
          </div>

          {/* Selected Tools */}
          {selectedTools && selectedTools.length > 0 && (
            <div>
              <span className="text-slate-500 block mb-1 text-[11px] uppercase tracking-wider">Executed Analytics Tools:</span>
              <div className="flex flex-wrap gap-1.5">
                {selectedTools.map((tool) => (
                  <span key={tool} className="rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2 py-0.5 text-[11px] flex items-center gap-1">
                    <Database className="h-3 w-3" />
                    {tool}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Trace Steps Timeline */}
          <div>
            <span className="text-slate-500 block mb-2 text-[11px] uppercase tracking-wider">Layer Execution Timeline:</span>
            <div className="space-y-3 border-l-2 border-slate-800 pl-3">
              {trace.map((step, idx) => {
                const isLLM = step.execution_type === 'llm';
                return (
                  <div key={idx} className="relative group">
                    <div className="flex flex-wrap items-center gap-2 text-slate-300">
                      <CheckCircle2 className="h-3.5 w-3.5 text-indigo-400 shrink-0" />
                      <span className="font-semibold text-indigo-300">[{step.agent}]</span>
                      <span className="text-slate-200 font-medium">{step.action}</span>
                      {step.tool && <span className="text-emerald-400">({step.tool})</span>}

                      {/* Layer Execution Type Tag */}
                      {isLLM ? (
                        <span className="inline-flex items-center gap-1 rounded bg-purple-500/15 text-purple-300 border border-purple-500/30 px-1.5 py-0.2 text-[10px] font-semibold">
                          <Sparkles className="h-2.5 w-2.5 text-purple-400" />
                          LLM Call {step.model ? `(${step.model})` : ''}
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 rounded bg-amber-500/10 text-amber-300 border border-amber-500/20 px-1.5 py-0.2 text-[10px] font-semibold">
                          <Zap className="h-2.5 w-2.5 text-amber-400" />
                          Deterministic {step.model ? `(${step.model})` : ''}
                        </span>
                      )}
                    </div>
                    {step.output_summary && (
                      <div className="text-[11px] text-slate-400 ml-5 mt-1 bg-slate-900/40 p-1.5 rounded border border-slate-800/40">
                        ↳ {step.output_summary}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

