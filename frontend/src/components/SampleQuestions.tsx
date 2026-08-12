'use client';

import React from 'react';
import { EXECUTIVE_QUESTIONS } from './Sidebar';

interface SampleQuestionsProps {
  onSelectQuestion: (question: string, id: string) => void;
  activeId?: string | null;
}

export const SampleQuestions: React.FC<SampleQuestionsProps> = ({ onSelectQuestion, activeId }) => {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
      {EXECUTIVE_QUESTIONS.map((q) => {
        const Icon = q.icon;
        const isActive = activeId === q.id;
        return (
          <button
            key={q.id}
            onClick={() => onSelectQuestion(q.query, q.id)}
            className={`flex items-start gap-3 rounded-2xl border p-3.5 text-left transition-all duration-200 ${
              isActive
                ? 'bg-indigo-600/20 border-indigo-500 shadow-lg shadow-indigo-500/10'
                : `bg-slate-900/80 border-slate-800 ${q.borderColor} hover:bg-slate-800/60`
            }`}
          >
            <div className={`p-2 rounded-xl border ${q.badgeBg} shrink-0 mt-0.5`}>
              <Icon className={`h-4 w-4 ${q.color}`} />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-1.5 mb-1">
                <span className={`text-[10px] font-mono font-bold px-1.5 py-0.5 rounded border ${q.badgeBg} ${q.badgeText}`}>
                  {q.code}
                </span>
                <span className="text-[10px] uppercase font-semibold text-slate-400 truncate">
                  {q.category}
                </span>
              </div>
              <div className="text-xs font-semibold text-slate-200 line-clamp-1">{q.title}</div>
              <div className="text-[11px] text-slate-400 line-clamp-1 mt-0.5">{q.query}</div>
            </div>
          </button>
        );
      })}
    </div>
  );
};
