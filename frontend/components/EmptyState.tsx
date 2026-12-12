'use client';

import React from 'react';
import { Database, PlusCircle, ArrowRight, Compass } from 'lucide-react';

interface EmptyStateProps {
  title?: string;
  description?: string;
  guidanceText?: string;
  actionText?: string;
  onAction?: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  title = 'No real data yet',
  description = 'Data will automatically appear here as live business operations run.',
  guidanceText,
  actionText,
  onAction,
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-8 rounded-2xl bg-[#0F172A]/70 border border-slate-800 text-center space-y-3 my-4">
      <div className="w-12 h-12 rounded-2xl bg-[#D4AF37]/10 border border-[#D4AF37]/30 flex items-center justify-center text-[#D4AF37] shadow-[0_0_15px_rgba(212,175,55,0.15)]">
        <Database className="w-6 h-6" />
      </div>
      <div>
        <h4 className="text-sm font-extrabold text-white">{title}</h4>
        <p className="text-xs text-slate-400 max-w-md mt-1">{description}</p>
      </div>

      {guidanceText && (
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#D4AF37]/10 border border-[#D4AF37]/20 text-xs text-[#D4AF37] font-semibold max-w-md">
          <Compass className="w-4 h-4 shrink-0 text-[#D4AF37]" />
          <span>{guidanceText}</span>
        </div>
      )}

      {actionText && onAction && (
        <button
          onClick={onAction}
          className="btn btn-gold text-xs px-4 py-1.5 rounded-xl font-bold flex items-center gap-1.5 mt-2 shadow-[0_0_15px_rgba(212,175,55,0.2)]"
        >
          <PlusCircle className="w-3.5 h-3.5" />
          <span>{actionText}</span>
          <ArrowRight className="w-3 h-3 ml-1" />
        </button>
      )}
    </div>
  );
};
