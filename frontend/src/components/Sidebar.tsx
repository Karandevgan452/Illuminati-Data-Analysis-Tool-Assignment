'use client';

import React, { useState } from 'react';
import {
  Layers,
  Award,
  ShoppingBag,
  Flame,
  MapPin,
  Calendar,
  Sparkles,
  TrendingDown,
  Search,
  Loader2,
  Trash2,
  ChevronRight,
  Database,
  CheckCircle2,
  X,
} from 'lucide-react';
import { SystemMetadata } from '@/types';

export interface QuestionItem {
  id: string;
  code: string;
  title: string;
  category: string;
  query: string;
  icon: React.ComponentType<{ className?: string }>;
  color: string;
  badgeBg: string;
  badgeText: string;
  borderColor: string;
}

export const EXECUTIVE_QUESTIONS: QuestionItem[] = [
  {
    id: 'q1',
    code: 'Q1',
    title: 'Overall 3-Month Metrics',
    category: 'Overview',
    query: 'What were the total revenue, orders, and average order value for the last 3 months?',
    icon: Layers,
    color: 'text-indigo-400',
    badgeBg: 'bg-indigo-500/10 border-indigo-500/20',
    badgeText: 'text-indigo-400',
    borderColor: 'hover:border-indigo-500/40',
  },
  {
    id: 'q2',
    code: 'Q2',
    title: 'Top & Bottom 5 Stores',
    category: 'Stores',
    query: 'Which are the top 5 and bottom 5 stores by revenue?',
    icon: Award,
    color: 'text-emerald-400',
    badgeBg: 'bg-emerald-500/10 border-emerald-500/20',
    badgeText: 'text-emerald-400',
    borderColor: 'hover:border-emerald-500/40',
  },
  {
    id: 'q3',
    code: 'Q3',
    title: 'Sales Channel Performance',
    category: 'Channels',
    query: 'What is the performance breakdown across sales channels (Dine-in, Swiggy, Takeaway, Zomato)?',
    icon: ShoppingBag,
    color: 'text-violet-400',
    badgeBg: 'bg-violet-500/10 border-violet-500/20',
    badgeText: 'text-violet-400',
    borderColor: 'hover:border-violet-500/40',
  },
  {
    id: 'q4',
    code: 'Q4',
    title: 'Top SKUs (Qty & Revenue)',
    category: 'Menu SKUs',
    query: 'Which are the top 5 SKUs by quantity sold and top 5 SKUs by revenue?',
    icon: Flame,
    color: 'text-amber-400',
    badgeBg: 'bg-amber-500/10 border-amber-500/20',
    badgeText: 'text-amber-400',
    borderColor: 'hover:border-amber-500/40',
  },
  {
    id: 'q5',
    code: 'Q5',
    title: 'City Revenue Trends',
    category: 'Geography',
    query: 'Which cities have shown a decline in revenue over the last 3 months?',
    icon: MapPin,
    color: 'text-cyan-400',
    badgeBg: 'bg-cyan-500/10 border-cyan-500/20',
    badgeText: 'text-cyan-400',
    borderColor: 'hover:border-cyan-500/40',
  },
  {
    id: 'q6',
    code: 'Q6',
    title: 'Weekend vs Weekday',
    category: 'Schedule',
    query: 'How does weekend performance compare to weekday performance?',
    icon: Calendar,
    color: 'text-blue-400',
    badgeBg: 'bg-blue-500/10 border-blue-500/20',
    badgeText: 'text-blue-400',
    borderColor: 'hover:border-blue-500/40',
  },
  {
    id: 'q7',
    code: 'Q7',
    title: 'Festive Period Analysis',
    category: 'Festivals',
    query: 'What was the performance impact during festive periods (Pujo, Diwali, New Year)?',
    icon: Sparkles,
    color: 'text-purple-400',
    badgeBg: 'bg-purple-500/10 border-purple-500/20',
    badgeText: 'text-purple-400',
    borderColor: 'hover:border-purple-500/40',
  },
  {
    id: 'q8',
    code: 'Q8',
    title: 'Consistently Declining Stores',
    category: 'Root Cause',
    query: 'Which stores have consistently declined in the last 3 months, and what are the key reasons?',
    icon: TrendingDown,
    color: 'text-rose-400',
    badgeBg: 'bg-rose-500/10 border-rose-500/20',
    badgeText: 'text-rose-400',
    borderColor: 'hover:border-rose-500/40',
  },
];

interface SidebarProps {
  onSelectQuestion: (query: string, id: string) => void;
  activeQuestionId: string | null;
  isLoading: boolean;
  isOpen: boolean;
  onCloseMobile: () => void;
  onClearMessages: () => void;
  hasMessages: boolean;
  metadata: SystemMetadata | null;
}

export const Sidebar: React.FC<SidebarProps> = ({
  onSelectQuestion,
  activeQuestionId,
  isLoading,
  isOpen,
  onCloseMobile,
  onClearMessages,
  hasMessages,
  metadata,
}) => {
  const [searchTerm, setSearchTerm] = useState('');

  const filteredQuestions = EXECUTIVE_QUESTIONS.filter(
    (q) =>
      q.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      q.query.toLowerCase().includes(searchTerm.toLowerCase()) ||
      q.category.toLowerCase().includes(searchTerm.toLowerCase()) ||
      q.code.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <>
      {/* Mobile Overlay */}
      {isOpen && (
        <div
          onClick={onCloseMobile}
          className="fixed inset-0 z-40 bg-slate-950/80 backdrop-blur-sm lg:hidden transition-opacity"
        />
      )}

      {/* Sidebar Panel */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-50 flex flex-col w-80 shrink-0 bg-slate-900/95 border-r border-slate-800/80 backdrop-blur-xl transition-all duration-300 transform ${
          isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        } ${!isOpen ? 'lg:hidden' : 'lg:flex'}`}
      >
        {/* Sidebar Header */}
        <div className="p-4 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <h2 className="text-xs font-bold uppercase tracking-wider text-slate-200">
                Executive Queries
              </h2>
              <p className="text-[11px] text-slate-400">8 Benchmark Evaluation Suite</p>
            </div>
          </div>

          <button
            onClick={onCloseMobile}
            className="lg:hidden p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Filter/Search Bar */}
        <div className="p-3 border-b border-slate-800/50">
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search Q1–Q8 queries..."
              className="w-full rounded-xl bg-slate-950/60 border border-slate-800 pl-8 pr-3 py-1.5 text-xs text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Query List */}
        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {filteredQuestions.map((q) => {
            const Icon = q.icon;
            const isActive = activeQuestionId === q.id;
            const isCurrentlyLoading = isActive && isLoading;

            return (
              <button
                key={q.id}
                onClick={() => {
                  onSelectQuestion(q.query, q.id);
                  onCloseMobile();
                }}
                disabled={isLoading}
                className={`w-full text-left p-3 rounded-xl border transition-all duration-200 group relative ${
                  isActive
                    ? 'bg-indigo-600/15 border-indigo-500/60 shadow-lg shadow-indigo-500/10'
                    : `bg-slate-950/40 border-slate-800/80 ${q.borderColor} hover:bg-slate-800/50`
                } disabled:opacity-60`}
              >
                <div className="flex items-start justify-between gap-2 mb-1.5">
                  <div className="flex items-center gap-2 min-w-0">
                    <span
                      className={`inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold border ${q.badgeBg} ${q.badgeText}`}
                    >
                      {q.code}
                    </span>
                    <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider truncate">
                      {q.category}
                    </span>
                  </div>

                  {isCurrentlyLoading ? (
                    <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-400 shrink-0" />
                  ) : isActive ? (
                    <CheckCircle2 className="h-3.5 w-3.5 text-indigo-400 shrink-0" />
                  ) : (
                    <ChevronRight className="h-3.5 w-3.5 text-slate-600 group-hover:text-slate-300 shrink-0 transition-colors" />
                  )}
                </div>

                <div className="flex items-center gap-2">
                  <Icon className={`h-4 w-4 shrink-0 ${q.color}`} />
                  <span className="text-xs font-semibold text-slate-200 group-hover:text-white line-clamp-1">
                    {q.title}
                  </span>
                </div>

                <p className="text-[11px] text-slate-400 mt-1 line-clamp-2 leading-relaxed pl-6">
                  {q.query}
                </p>
              </button>
            );
          })}

          {filteredQuestions.length === 0 && (
            <div className="text-center py-6 text-xs text-slate-500">
              No matching executive queries found
            </div>
          )}
        </div>

        {/* Sidebar Footer */}
        <div className="p-3 border-t border-slate-800/80 bg-slate-950/60 space-y-3">
          {hasMessages && (
            <button
              onClick={onClearMessages}
              className="w-full flex items-center justify-center gap-2 rounded-xl bg-slate-900 border border-slate-800 hover:border-slate-700 hover:bg-slate-800/80 px-3 py-2 text-xs font-medium text-slate-300 hover:text-white transition-colors"
            >
              <Trash2 className="h-3.5 w-3.5 text-slate-400" />
              <span>Reset Chat Thread</span>
            </button>
          )}

          {metadata && (
            <div className="rounded-xl bg-slate-900/90 border border-slate-800/70 p-3 text-[11px] space-y-1.5">
              <div className="flex items-center justify-between text-slate-300 font-medium">
                <span className="flex items-center gap-1.5">
                  <Database className="h-3.5 w-3.5 text-indigo-400" /> DuckDB Analytics
                </span>
                <span className="text-[10px] font-mono text-emerald-400 bg-emerald-500/10 px-1.5 py-0.5 rounded border border-emerald-500/20">
                  Ready
                </span>
              </div>
              <div className="text-slate-400 flex items-center justify-between pt-1 border-t border-slate-800/60 text-[10px]">
                <span>Stores: <strong className="text-slate-200">{metadata.total_stores}</strong></span>
                <span>Orders: <strong className="text-slate-200">{metadata.total_orders.toLocaleString()}</strong></span>
              </div>
            </div>
          )}
        </div>
      </aside>
    </>
  );
};
