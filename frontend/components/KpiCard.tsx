'use client';

import React, { useState } from 'react';
import { ArrowUpRight, ArrowDownRight, Minus, HelpCircle, X } from 'lucide-react';

interface KpiCardProps {
  title: string;
  value: string | number;
  change?: string;
  trend?: 'positive' | 'negative' | 'neutral' | 'warning';
  subtext?: string;
  icon?: React.ElementType;
  loading?: boolean;
  tooltipExplanation?: string;
}

export const KpiCard: React.FC<KpiCardProps> = ({
  title,
  value,
  change,
  trend = 'positive',
  subtext,
  icon: Icon,
  loading = false,
  tooltipExplanation,
}) => {
  const [showTooltip, setShowTooltip] = useState(false);

  if (loading) {
    return (
      <div className="glass-card flex flex-col justify-between h-32 animate-gold-pulse">
        <div className="flex items-center justify-between">
          <div className="h-3 w-28 bg-[#112240] rounded-md" />
          <div className="w-8 h-8 rounded-lg bg-[#112240]" />
        </div>
        <div className="h-7 w-36 bg-[#112240] rounded-md" />
        <div className="h-3 w-20 bg-[#112240] rounded-md" />
      </div>
    );
  }

  const getTrendBadge = () => {
    if (!change) return null;
    if (trend === 'positive') {
      return (
        <span className="flex items-center gap-1 text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
          <ArrowUpRight className="w-3 h-3" /> {change}
        </span>
      );
    }
    if (trend === 'warning') {
      return (
        <span className="flex items-center gap-1 text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-400 border border-amber-500/30">
          <ArrowUpRight className="w-3 h-3" /> {change}
        </span>
      );
    }
    if (trend === 'negative') {
      return (
        <span className="flex items-center gap-1 text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-400 border border-rose-500/30">
          <ArrowDownRight className="w-3 h-3" /> {change}
        </span>
      );
    }
    return (
      <span className="flex items-center gap-1 text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-slate-500/15 text-slate-300 border border-slate-500/30">
        <Minus className="w-3 h-3" /> {change}
      </span>
    );
  };

  return (
    <div className="glass-card group relative flex flex-col justify-between overflow-hidden hover:border-[#D4AF37]/50 hover:shadow-[0_0_25px_rgba(212,175,55,0.2)]">
      {/* Subtle Background Glow */}
      <div className="absolute -top-10 -right-10 w-24 h-24 bg-[#D4AF37]/10 rounded-full blur-2xl group-hover:bg-[#D4AF37]/20 transition-all pointer-events-none" />

      {/* Card Header */}
      <div className="flex items-center justify-between gap-2 mb-2">
        <div className="flex items-center gap-1.5 min-w-0">
          <span className="text-xs font-semibold text-slate-400 tracking-wide truncate">
            {title}
          </span>

          {tooltipExplanation && (
            <button
              onClick={() => setShowTooltip(!showTooltip)}
              className="text-slate-400 hover:text-[#D4AF37] transition-colors p-0.5"
              title="What is this metric?"
            >
              <HelpCircle className="w-3.5 h-3.5 text-[#D4AF37]/80" />
            </button>
          )}
        </div>

        {Icon && (
          <div className="flex items-center justify-center w-8 h-8 rounded-lg bg-[#0F172A] border border-[#D4AF37]/30 text-[#D4AF37] group-hover:scale-110 transition-transform shrink-0">
            <Icon className="w-4 h-4 drop-shadow-[0_0_6px_#D4AF37]" />
          </div>
        )}
      </div>

      {/* Main Metric Value */}
      <div className="flex items-baseline justify-between gap-2 my-1">
        <span className="text-2xl font-black tracking-tight text-white group-hover:text-[#F5E5A3] transition-colors">
          {value}
        </span>
        {getTrendBadge()}
      </div>

      {/* Subtext */}
      {subtext && (
        <div className="text-[11px] text-slate-400 font-medium mt-1 truncate">
          {subtext}
        </div>
      )}

      {/* Metric Info Tooltip Modal */}
      {showTooltip && (
        <div className="absolute inset-0 bg-[#08111F]/95 border border-[#D4AF37]/40 p-3 rounded-2xl flex flex-col justify-between z-20 animate-fadeIn text-xs">
          <div className="flex items-start justify-between gap-2">
            <span className="font-extrabold text-[#D4AF37] text-[11px]">
              Metric Info: {title}
            </span>
            <button
              onClick={() => setShowTooltip(false)}
              className="text-slate-400 hover:text-white"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
          <p className="text-slate-200 text-[10.5px] leading-snug my-1">
            {tooltipExplanation}
          </p>
          <div className="text-[9.5px] text-[#D4AF37] font-semibold">
            Helps you make fast profit decisions.
          </div>
        </div>
      )}
    </div>
  );
};
