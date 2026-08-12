'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2, Sparkles, Trash2, ArrowRight, BarChart3, Database, ShieldCheck, Zap } from 'lucide-react';
import { sendChatMessage, fetchMetadata } from '@/lib/api';
import { ChatMessage, SystemMetadata } from '@/types';
import { Sidebar, EXECUTIVE_QUESTIONS } from './Sidebar';
import { Header } from './Header';
import { MetricCards } from './MetricCards';
import { DataTable } from './DataTable';
import { AnalyticsCharts } from './AnalyticsCharts';
import { DeveloperTraceModal } from './DeveloperTraceModal';
import { MarkdownRenderer } from './MarkdownRenderer';

interface ExtendedChatMessage extends ChatMessage {
  questionId?: string;
}

export const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<ExtendedChatMessage[]>([]);
  const [inputQuestion, setInputQuestion] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [activeQuestionId, setActiveQuestionId] = useState<string | null>(null);
  const [isSidebarOpen, setIsSidebarOpen] = useState<boolean>(true);
  const [metadata, setMetadata] = useState<SystemMetadata | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  useEffect(() => {
    fetchMetadata()
      .then(setMetadata)
      .catch(() => setMetadata(null));
  }, []);

  const handleSend = async (questionText?: string, questionId?: string) => {
    const query = questionText || inputQuestion.trim();
    if (!query || isLoading) return;

    // Determine matching question ID if not provided explicitly
    let matchedId = questionId;
    if (!matchedId) {
      const found = EXECUTIVE_QUESTIONS.find(
        (q) => q.query.toLowerCase() === query.toLowerCase()
      );
      if (found) matchedId = found.id;
    }

    const userMsg: ExtendedChatMessage = {
      id: `user_${Date.now()}`,
      role: 'user',
      content: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      questionId: matchedId,
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!questionText) setInputQuestion('');
    setIsLoading(true);
    setErrorMessage(null);
    if (matchedId) setActiveQuestionId(matchedId);

    try {
      const res = await sendChatMessage(query);
      const assistantMsg: ExtendedChatMessage = {
        id: `assistant_${Date.now()}`,
        role: 'assistant',
        content: res.answer,
        response: res,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        questionId: matchedId,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err: any) {
      setErrorMessage(err.message || 'An error occurred while connecting to analytics service.');
    } fontinally:
    setIsLoading(false);
  };

  // Helper to fix syntax error: finally block
  return (
    <div className="flex flex-col h-screen w-full bg-slate-950 overflow-hidden text-slate-100">
      {/* Top Header */}
      <Header
        onToggleSidebar={() => setIsSidebarOpen(!isSidebarOpen)}
        isSidebarOpen={isSidebarOpen}
        metadata={metadata}
      />

      {/* Main Content Area (Sidebar + Chat Area) */}
      <div className="flex flex-1 overflow-hidden relative">
        {/* Left Sidebar for Q1 to Q8 Queries */}
        <Sidebar
          onSelectQuestion={(q, id) => handleSend(q, id)}
          activeQuestionId={activeQuestionId}
          isLoading={isLoading}
          isOpen={isSidebarOpen}
          onCloseMobile={() => setIsSidebarOpen(false)}
          onClearMessages={() => {
            setMessages([]);
            setActiveQuestionId(null);
          }}
          hasMessages={messages.length > 0}
          metadata={metadata}
        />

        {/* Main Workspace (Full height for LLM Responses) */}
        <div className="flex-1 flex flex-col h-full overflow-hidden bg-slate-950">
          {/* Sub-header for active session */}
          {messages.length > 0 && (
            <div className="px-6 py-2.5 bg-slate-900/60 border-b border-slate-800/80 flex items-center justify-between text-xs">
              <div className="flex items-center gap-2">
                <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse"></span>
                <span className="font-semibold text-slate-300">Active Intelligence Session</span>
                <span className="text-slate-600">•</span>
                <span className="text-slate-400">{messages.length} messages</span>
              </div>

              <button
                onClick={() => {
                  setMessages([]);
                  setActiveQuestionId(null);
                }}
                className="flex items-center gap-1.5 text-slate-400 hover:text-rose-400 transition-colors text-[11px]"
              >
                <Trash2 className="h-3.5 w-3.5" /> Clear Session
              </button>
            </div>
          )}

          {/* Chat Timeline (Full width & height for responses) */}
          <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-6">
            {messages.length === 0 && (
              <div className="max-w-4xl mx-auto py-8">
                {/* Hero Welcome Banner */}
                <div className="glass-card rounded-3xl p-8 border border-slate-800 bg-slate-900/80 text-center shadow-2xl relative overflow-hidden mb-8">
                  <div className="absolute top-0 left-1/2 -translate-x-1/2 w-96 h-32 bg-indigo-600/10 blur-3xl rounded-full pointer-events-none" />
                  
                  <div className="inline-flex items-center gap-2 rounded-full bg-indigo-500/10 border border-indigo-500/20 px-3.5 py-1 text-xs font-semibold text-indigo-400 mb-4">
                    <Sparkles className="h-3.5 w-3.5" /> QuickBite QSR Enterprise Analytics
                  </div>

                  <h2 className="text-2xl md:text-3xl font-extrabold text-white tracking-tight mb-3">
                    Agentic AI Business Intelligence Engine
                  </h2>
                  
                  <p className="text-sm text-slate-400 max-w-2xl mx-auto leading-relaxed mb-6">
                    Query store performance, SKU rankings, sales channels, festive trends, and 3-month store revenue declines using natural language or select an executive benchmark query from the sidebar.
                  </p>

                  {/* Feature Highlights Grid */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-left border-t border-slate-800/80 pt-6 mt-6">
                    <div className="p-3.5 rounded-2xl bg-slate-950/60 border border-slate-800/80">
                      <div className="flex items-center gap-2 text-indigo-400 text-xs font-bold uppercase tracking-wider mb-1">
                        <Database className="h-4 w-4" /> DuckDB Analytics
                      </div>
                      <p className="text-xs text-slate-400">Sub-second SQL aggregations over 8.9k store transactions.</p>
                    </div>

                    <div className="p-3.5 rounded-2xl bg-slate-950/60 border border-slate-800/80">
                      <div className="flex items-center gap-2 text-emerald-400 text-xs font-bold uppercase tracking-wider mb-1">
                        <Zap className="h-4 w-4" /> Multi-Agent Routing
                      </div>
                      <p className="text-xs text-slate-400">Intelligent query classification & dynamic tool execution.</p>
                    </div>

                    <div className="p-3.5 rounded-2xl bg-slate-950/60 border border-slate-800/80">
                      <div className="flex items-center gap-2 text-rose-400 text-xs font-bold uppercase tracking-wider mb-1">
                        <ShieldCheck className="h-4 w-4" /> Root-Cause Analysis
                      </div>
                      <p className="text-xs text-slate-400">Identifies consistent monotonic revenue decline factors.</p>
                    </div>
                  </div>
                </div>

                {/* Quick Start Executive Prompts */}
                <div>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3 flex items-center gap-2">
                    <BarChart3 className="h-4 w-4 text-indigo-400" /> Executive Benchmark Queries (Q1–Q8)
                  </h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                    {EXECUTIVE_QUESTIONS.map((q) => {
                      const Icon = q.icon;
                      return (
                        <button
                          key={q.id}
                          onClick={() => handleSend(q.query, q.id)}
                          className={`flex items-start gap-3 rounded-2xl border p-3.5 text-left transition-all duration-200 bg-slate-900/80 border-slate-800 ${q.borderColor} hover:bg-slate-800/60 group`}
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
                            <div className="text-xs font-semibold text-slate-200 group-hover:text-white line-clamp-1">
                              {q.title}
                            </div>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </div>
              </div>
            )}

            {/* Chat Timeline Messages */}
            {messages.map((msg) => {
              const matchedQ = EXECUTIVE_QUESTIONS.find((q) => q.id === msg.questionId);

              return (
                <div
                  key={msg.id}
                  className={`flex gap-3 max-w-5xl mx-auto ${
                    msg.role === 'user' ? 'justify-end' : 'justify-start'
                  }`}
                >
                  {msg.role === 'assistant' && (
                    <div className="h-9 w-9 rounded-2xl bg-gradient-to-tr from-indigo-600 to-violet-600 flex items-center justify-center text-white shrink-0 mt-1 shadow-lg shadow-indigo-500/20 border border-indigo-400/30">
                      <Bot className="h-5 w-5" />
                    </div>
                  )}

                  <div className={`space-y-1.5 ${msg.role === 'user' ? 'max-w-2xl' : 'w-full'}`}>
                    {/* Header line for message */}
                    <div className="flex items-center gap-2 px-1">
                      <span className="text-xs font-semibold text-slate-300">
                        {msg.role === 'user' ? 'Executive Query' : 'QuickBite Intelligence Agent'}
                      </span>
                      <span className="text-[10px] text-slate-500">{msg.timestamp}</span>

                      {matchedQ && (
                        <span className={`ml-auto text-[10px] font-mono font-bold px-2 py-0.5 rounded-full border ${matchedQ.badgeBg} ${matchedQ.badgeText}`}>
                          {matchedQ.code}: {matchedQ.title}
                        </span>
                      )}
                    </div>

                    {/* Message Card */}
                    <div
                      className={`rounded-3xl p-6 ${
                        msg.role === 'user'
                          ? 'bg-gradient-to-r from-indigo-600 to-violet-600 text-white shadow-xl shadow-indigo-500/10'
                          : 'glass-card border border-slate-800 bg-slate-900/90 text-slate-200 shadow-2xl'
                      }`}
                    >
                      {/* Markdown LLM Content */}
                      {msg.role === 'user' ? (
                        <div className="text-sm font-medium leading-relaxed">{msg.content}</div>
                      ) : (
                        <MarkdownRenderer content={msg.content} />
                      )}

                      {/* Assistant Tool Results: Metric Cards, Charts, Data Tables, Trace Modal */}
                      {msg.role === 'assistant' && msg.response && (
                        <div className="mt-6 pt-5 border-t border-slate-800/80 space-y-6">
                          <MetricCards toolResults={msg.response.tool_results} />
                          <AnalyticsCharts toolResults={msg.response.tool_results} />
                          <DataTable toolResults={msg.response.tool_results} />
                          <DeveloperTraceModal
                            requestId={msg.response.request_id}
                            intent={msg.response.intent}
                            selectedTools={Object.keys(msg.response.tool_results)}
                            trace={msg.response.agent_trace}
                          />
                        </div>
                      )}
                    </div>
                  </div>

                  {msg.role === 'user' && (
                    <div className="h-9 w-9 rounded-2xl bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-300 shrink-0 mt-1">
                      <User className="h-5 w-5" />
                    </div>
                  )}
                </div>
              );
            })}

            {/* Loading Indicator */}
            {isLoading && (
              <div className="flex gap-3 justify-start max-w-5xl mx-auto">
                <div className="h-9 w-9 rounded-2xl bg-indigo-600 flex items-center justify-center text-white shrink-0 mt-1 animate-pulse shadow-lg shadow-indigo-500/20">
                  <Bot className="h-5 w-5" />
                </div>
                <div className="glass-card rounded-2xl p-4 border border-slate-800 bg-slate-900/90 flex items-center gap-3 text-slate-300 text-xs shadow-xl">
                  <Loader2 className="h-4 w-4 animate-spin text-indigo-400" />
                  <span>Orchestrating agents & executing DuckDB analytics for query...</span>
                </div>
              </div>
            )}

            {/* Error Banner */}
            {errorMessage && (
              <div className="max-w-5xl mx-auto rounded-2xl border border-rose-500/30 bg-rose-500/10 p-4 text-xs text-rose-300 flex items-center justify-between">
                <span>{errorMessage}</span>
                <button
                  onClick={() => setErrorMessage(null)}
                  className="text-rose-400 hover:text-white font-bold text-xs"
                >
                  Dismiss
                </button>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Bottom Input Form */}
          <div className="p-4 bg-slate-950/90 border-t border-slate-800/80 backdrop-blur-xl">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSend();
              }}
              className="max-w-5xl mx-auto relative flex items-center"
            >
              <input
                type="text"
                value={inputQuestion}
                onChange={(e) => setInputQuestion(e.target.value)}
                placeholder="Ask a question about QuickBite store sales, SKUs, channels, or decline factors (e.g. 'Which stores declined and why?')..."
                disabled={isLoading}
                className="w-full rounded-2xl bg-slate-900/90 border border-slate-700/80 px-5 py-4 text-sm text-white placeholder-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 shadow-2xl disabled:opacity-50 pr-14"
              />
              <button
                type="submit"
                disabled={isLoading || !inputQuestion.trim()}
                className="absolute right-2.5 flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 text-white shadow-lg shadow-indigo-500/20 hover:from-indigo-500 hover:to-violet-400 disabled:opacity-40 transition-all"
                title="Send query"
              >
                {isLoading ? (
                  <Loader2 className="h-4 w-4 animate-spin text-white" />
                ) : (
                  <Send className="h-4 w-4" />
                )}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};
