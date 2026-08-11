'use client';

import React from 'react';
import { HelpCircle, TrendingDown, Award, ShoppingBag, MapPin, Calendar, Flame, Layers } from 'lucide-react';

interface SampleQuestionsProps {
  onSelectQuestion: (question: string) => void;
}

const QUESTIONS = [
  {
    id: 'q1',
    title: 'Q1: Overall 3-Month Metrics',
    query: 'What were the total revenue, orders, and average order value for the last 3 months?',
    icon: Layers,
    color: 'text-indigo-400 border-indigo-500/20 bg-indigo-500/10 hover:bg-indigo-500/20',
  },
  {
    id: 'q2',
    title: 'Q2: Top & Bottom 5 Stores',
    query: 'Which are the top 5 and bottom 5 stores by revenue?',
    icon: Award,
    color: 'text-emerald-400 border-emerald-500/20 bg-emerald-500/10 hover:bg-emerald-500/20',
  },
  {
    id: 'q3',
    title: 'Q3: Sales Channel Performance',
    query: 'What is the performance breakdown across sales channels (Dine-in, Swiggy, Takeaway, Zomato)?',
    icon: ShoppingBag,
    color: 'text-violet-400 border-violet-500/20 bg-violet-500/10 hover:bg-violet-500/20',
  },
  {
    id: 'q4',
    title: 'Q4: Top SKUs (Qty & Revenue)',
    query: 'Which are the top 5 SKUs by quantity sold and top 5 SKUs by revenue?',
    icon: Flame,
    color: 'text-amber-400 border-amber-500/20 bg-amber-500/10 hover:bg-amber-500/20',
  },
  {
    id: 'q5',
    title: 'Q5: City Revenue Trends',
    query: 'Which cities have shown a decline in revenue over the last 3 months?',
    icon: MapPin,
    color: 'text-cyan-400 border-cyan-500/20 bg-cyan-500/10 hover:bg-cyan-500/20',
  },
  {
    id: 'q6',
    title: 'Q6: Weekend vs Weekday',
    query: 'How does weekend performance compare to weekday performance?',
    icon: Calendar,
    color: 'text-blue-400 border-blue-500/20 bg-blue-500/10 hover:bg-blue-500/20',
  },
  {
    id: 'q7',
    title: 'Q7: Festive Period Analysis',
    query: 'What was the performance impact during festive periods (Pujo, Diwali, New Year)?',
    icon: HelpCircle,
    color: 'text-purple-400 border-purple-500/20 bg-purple-500/10 hover:bg-purple-500/20',
  },
  {
    id: 'q8',
    title: 'Q8: Consistently Declining Stores (Root Cause)',
    query: 'Which stores have consistently declined in the last 3 months, and what are the key reasons?',
    icon: TrendingDown,
    color: 'text-rose-400 border-rose-500/20 bg-rose-500/10 hover:bg-rose-500/20 font-medium',
  },
];

export const SampleQuestions: React.FC<SampleQuestionsProps> = ({ onSelectQuestion }) => {
  return (
    <div className="mb-6">
      <div className="mb-3 flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
          <SparklesIcon className="h-3.5 w-3.5 text-indigo-400" /> Executive Questions & Evaluation Shortcuts
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
        {QUESTIONS.map((q) => {
          const Icon = q.icon;
          return (
            <button
              key={q.id}
              onClick={() => onSelectQuestion(q.query)}
              className={`flex items-start gap-2.5 rounded-xl border p-3 text-left transition-all duration-150 ${q.color}`}
            >
              <Icon className="h-4 w-4 shrink-0 mt-0.5" />
              <div className="min-w-0">
                <div className="text-xs font-semibold text-slate-200">{q.title}</div>
                <div className="text-[11px] text-slate-400 line-clamp-1 mt-0.5">{q.query}</div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
};

const SparklesIcon = ({ className }: { className?: string }) => (
  <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
  </svg>
);
