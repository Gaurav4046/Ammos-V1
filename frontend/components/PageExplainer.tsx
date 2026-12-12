'use client';

import React, { useState } from 'react';
import { HelpCircle, ChevronDown, ChevronUp, Sparkles, Clock, CheckSquare, LogOut } from 'lucide-react';

interface PageExplainerProps {
  title: string;
  whatIsThisPage: string;
  whenToOpen: string;
  whatActionsToPerform: string;
  whenToLeave: string;
  description?: string;
  howItHelps?: string;
}

export const PageExplainer: React.FC<PageExplainerProps> = ({
  title,
  whatIsThisPage,
  whenToOpen,
  whatActionsToPerform,
  whenToLeave,
  description,
  howItHelps,
}) => {
  const [isOpen, setIsOpen] = useState(false);

  const whatText = whatIsThisPage || description || '';
  const actionsText = whatActionsToPerform || howItHelps || '';

  return (
    <div className="mb-4 rounded-xl bg-gradient-to-r from-[#0F172A] via-[#112240] to-[#0F172A] border border-[#D4AF37]/25 overflow-hidden transition-all shadow-md">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-4 py-2.5 flex items-center justify-between text-left hover:bg-[#D4AF37]/5 transition-colors"
      >
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded-lg bg-[#D4AF37]/15 border border-[#D4AF37]/40 flex items-center justify-center text-[#D4AF37]">
            <HelpCircle className="w-3.5 h-3.5" />
          </div>
          <div>
            <span className="text-xs font-black text-white tracking-wide">
              What does this page do?
            </span>
            <span className="text-[10px] text-slate-400 font-medium ml-2 hidden sm:inline">
              (Owner guide: 4 key questions answered in plain English)
            </span>
          </div>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-[#D4AF37] font-bold">
          <span>{isOpen ? 'Hide Explanation' : 'Explain Page'}</span>
          {isOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </div>
      </button>

      {isOpen && (
        <div className="px-4 py-3.5 border-t border-[#D4AF37]/15 bg-[#08111F]/90 text-xs space-y-3">
          {/* 1. What is this page? */}
          <div className="flex items-start gap-2.5">
            <Sparkles className="w-4 h-4 text-[#D4AF37] shrink-0 mt-0.5" />
            <div>
              <span className="font-extrabold text-white text-[11px] block">1. What is this page?</span>
              <p className="text-slate-300 text-[11px] leading-relaxed">{whatText}</p>
            </div>
          </div>

          {/* 2. When should I open it? */}
          <div className="flex items-start gap-2.5 pt-2 border-t border-slate-800/80">
            <Clock className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <span className="font-extrabold text-emerald-400 text-[11px] block">2. When should I open it?</span>
              <p className="text-slate-300 text-[11px] leading-relaxed">{whenToOpen}</p>
            </div>
          </div>

          {/* 3. What actions can I perform here? */}
          <div className="flex items-start gap-2.5 pt-2 border-t border-slate-800/80">
            <CheckSquare className="w-4 h-4 text-[#D4AF37] shrink-0 mt-0.5" />
            <div>
              <span className="font-extrabold text-[#D4AF37] text-[11px] block">3. What actions can I perform here?</span>
              <p className="text-slate-300 text-[11px] leading-relaxed">{actionsText}</p>
            </div>
          </div>

          {/* 4. When should I leave this page? */}
          <div className="flex items-start gap-2.5 pt-2 border-t border-slate-800/80">
            <LogOut className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
            <div>
              <span className="font-extrabold text-rose-400 text-[11px] block">4. When should I leave this page?</span>
              <p className="text-slate-300 text-[11px] leading-relaxed">{whenToLeave}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
