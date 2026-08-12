'use client';

import React from 'react';

interface MarkdownRendererProps {
  content: string;
}

/**
 * Parses markdown text (headers, bold tags **, bullet points)
 * and renders clean, professional React elements with zero raw markdown syntax artifact (**).
 */
export const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({ content }) => {
  if (!content) return null;

  // Helper to parse inline bold text (**bold**) into JSX <strong> tags
  const renderInlineBold = (text: string) => {
    const parts = text.split(/(\*\*.*?\*\*)/g);
    return parts.map((part, index) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        const cleanText = part.slice(2, -2);
        return (
          <strong key={index} className="font-semibold text-slate-100">
            {cleanText}
          </strong>
        );
      }
      return part;
    });
  };

  // Split content into blocks by line breaks
  const lines = content.split('\n');

  return (
    <div className="space-y-3 text-sm leading-relaxed text-slate-300">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) return null;

        // 1. Headers (### Header)
        if (trimmed.startsWith('### ')) {
          const headerText = trimmed.replace(/^###\s+/, '');
          return (
            <h3 key={idx} className="text-base font-bold text-white tracking-tight pt-1 pb-1 border-b border-slate-800/80 mb-2">
              {renderInlineBold(headerText)}
            </h3>
          );
        }

        if (trimmed.startsWith('## ')) {
          const headerText = trimmed.replace(/^##\s+/, '');
          return (
            <h2 key={idx} className="text-lg font-bold text-white tracking-tight pt-2 pb-1 mb-2">
              {renderInlineBold(headerText)}
            </h2>
          );
        }

        // 2. Section Subheadings like **Key Takeaways:**
        if (trimmed.startsWith('**Key Takeaways:**') || trimmed.startsWith('Key Takeaways:')) {
          return (
            <div key={idx} className="text-xs font-bold uppercase tracking-wider text-indigo-400 mt-4 mb-2 flex items-center gap-1.5">
              <span className="h-1.5 w-1.5 rounded-full bg-indigo-400"></span>
              Key Takeaways
            </div>
          );
        }

        // 3. Bullet Points (- item or * item)
        if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
          const bulletContent = trimmed.replace(/^[-*]\s+/, '');
          
          // Check if bullet contains key-value pair like "- **Total Revenue**: ₹3,356,930.68"
          const kvMatch = bulletContent.match(/^\*\*(.*?)\*\*:\s*(.*)$/);
          if (kvMatch) {
            const [, key, val] = kvMatch;
            return (
              <div key={idx} className="flex items-center justify-between rounded-xl bg-slate-900/60 border border-slate-800/80 px-3.5 py-2 my-1">
                <span className="text-xs font-medium text-slate-400">{key}</span>
                <span className="text-xs font-mono font-semibold text-indigo-300">{val}</span>
              </div>
            );
          }

          return (
            <div key={idx} className="flex items-start gap-2 text-slate-300 my-1 pl-1">
              <span className="text-indigo-400 font-bold mt-1 text-xs">•</span>
              <span className="flex-1 text-xs leading-relaxed">{renderInlineBold(bulletContent)}</span>
            </div>
          );
        }

        // 4. Regular Paragraph
        return (
          <p key={idx} className="text-slate-300 text-sm leading-relaxed">
            {renderInlineBold(trimmed)}
          </p>
        );
      })}
    </div>
  );
};
