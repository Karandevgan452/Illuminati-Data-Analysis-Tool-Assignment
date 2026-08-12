'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2, Sparkles } from 'lucide-react';
import { sendChatMessage } from '@/lib/api';
import { ChatMessage } from '@/types';
import { SampleQuestions } from './SampleQuestions';
import { MetricCards } from './MetricCards';
import { DataTable } from './DataTable';
import { AnalyticsCharts } from './AnalyticsCharts';
import { DeveloperTraceModal } from './DeveloperTraceModal';
import { MarkdownRenderer } from './MarkdownRenderer';

export const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputQuestion, setInputQuestion] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSend = async (questionText?: string) => {
    const query = questionText || inputQuestion.trim();
    if (!query || isLoading) return;

    const userMsg: ChatMessage = {
      id: `user_${Date.now()}`,
      role: 'user',
      content: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!questionText) setInputQuestion('');
    setIsLoading(true);
    setErrorMessage(null);

    try {
      const res = await sendChatMessage(query);
      const assistantMsg: ChatMessage = {
        id: `assistant_${Date.now()}`,
        role: 'assistant',
        content: res.answer,
        response: res,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err: any) {
      setErrorMessage(err.message || 'An error occurred while connecting to analytics service.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-5rem)] max-w-7xl mx-auto px-4 py-4">
      {/* Sample Question Shortcuts */}
      <SampleQuestions onSelectQuestion={(q) => handleSend(q)} />

      {/* Chat Timeline */}
      <div className="flex-1 overflow-y-auto space-y-6 pr-2 mb-4">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-64 text-center glass-card rounded-2xl p-8 border border-slate-800">
            <div className="h-12 w-12 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center mb-4 text-indigo-400">
              <Bot className="h-6 w-6" />
            </div>
            <h2 className="text-lg font-bold text-white mb-2">Welcome to QuickBite Enterprise Analytics</h2>
            <p className="text-xs text-slate-400 max-w-md">
              Ask any natural-language business question or select an evaluation shortcut above to query store sales, SKU performance, channel breakdowns, or 3-month store decline root-causes.
            </p>
          </div>
        )}

        {messages.map((msg) => (
          <div key={msg.id} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
              <div className="h-8 w-8 rounded-xl bg-indigo-600 flex items-center justify-center text-white shrink-0 mt-1 shadow-md shadow-indigo-500/20">
                <Bot className="h-4 w-4" />
              </div>
            )}

            <div className={`max-w-3xl ${msg.role === 'user' ? 'w-auto' : 'w-full'}`}>
              <div className="flex items-center gap-2 mb-1">
                <span className="text-[11px] font-semibold text-slate-400">
                  {msg.role === 'user' ? 'You' : 'QuickBite Agent'}
                </span>
                <span className="text-[10px] text-slate-500">{msg.timestamp}</span>
              </div>

              {/* Message Bubble */}
              <div
                className={`rounded-2xl p-5 ${
                  msg.role === 'user'
                    ? 'bg-gradient-to-r from-indigo-600 to-violet-600 text-white shadow-lg shadow-indigo-500/10'
                    : 'glass-card border border-slate-800 bg-slate-900/90 text-slate-200'
                }`}
              >
                {/* Formatted Markdown Content */}
                {msg.role === 'user' ? (
                  <div className="text-sm font-medium leading-relaxed">{msg.content}</div>
                ) : (
                  <MarkdownRenderer content={msg.content} />
                )}

                {/* Structured Assistant Data (Metrics, Charts, Tables, Trace) */}
                {msg.role === 'assistant' && msg.response && (
                  <div className="mt-5 pt-4 border-t border-slate-800/80">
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
              <div className="h-8 w-8 rounded-xl bg-slate-800 flex items-center justify-center text-slate-300 shrink-0 mt-1">
                <User className="h-4 w-4" />
              </div>
            )}
          </div>
        ))}

        {/* Loading Indicator */}
        {isLoading && (
          <div className="flex gap-3 justify-start">
            <div className="h-8 w-8 rounded-xl bg-indigo-600 flex items-center justify-center text-white shrink-0 mt-1 animate-pulse">
              <Bot className="h-4 w-4" />
            </div>
            <div className="glass-card rounded-2xl p-4 border border-slate-800 bg-slate-900/90 flex items-center gap-3 text-slate-300 text-xs">
              <Loader2 className="h-4 w-4 animate-spin text-indigo-400" />
              <span>Orchestrating agents &amp; executing DuckDB analytics...</span>
            </div>
          </div>
        )}

        {/* Error Banner */}
        {errorMessage && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
            {errorMessage}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="relative flex items-center"
      >
        <input
          type="text"
          value={inputQuestion}
          onChange={(e) => setInputQuestion(e.target.value)}
          placeholder="Ask a question about QuickBite QSR performance (e.g. 'Which stores declined and why?')..."
          disabled={isLoading}
          className="w-full rounded-2xl bg-slate-900/90 border border-slate-700/80 px-5 py-4 text-sm text-white placeholder-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 shadow-2xl disabled:opacity-50 pr-14"
        />
        <button
          type="submit"
          disabled={isLoading || !inputQuestion.trim()}
          className="absolute right-2.5 flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 text-white shadow-lg shadow-indigo-500/20 hover:from-indigo-500 hover:to-violet-400 disabled:opacity-40 transition-all"
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
    </div>
  );
};
