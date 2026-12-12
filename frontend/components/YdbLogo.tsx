'use client';

import React from 'react';

interface YdbLogoProps {
  variant?: 'compact' | 'full' | 'hero';
  className?: string;
}

export const YdbLogo: React.FC<YdbLogoProps> = ({ variant = 'compact', className = '' }) => {
  if (variant === 'hero') {
    return (
      <div className={`flex flex-col items-center justify-center text-center p-6 ${className}`}>
        {/* Emblem YDB */}
        <div className="relative flex items-center justify-center gap-1 mb-2">
          {/* Y */}
          <span className="font-extrabold text-5xl tracking-tighter bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] bg-clip-text text-transparent drop-shadow-[0_2px_10px_rgba(212,175,55,0.4)]">
            Y
          </span>

          {/* D with Floating Gold Pixels */}
          <div className="relative flex items-center">
            {/* 3 Gold Pixels */}
            <div className="absolute -left-3 bottom-2 flex flex-col gap-1 z-10">
              <div className="w-1.5 h-1.5 bg-[#D4AF37] rounded-sm shadow-[0_0_6px_#D4AF37]" />
              <div className="w-1.5 h-1.5 bg-[#D4AF37] rounded-sm shadow-[0_0_6px_#D4AF37] ml-1" />
              <div className="w-1.5 h-1.5 bg-[#D4AF37] rounded-sm shadow-[0_0_6px_#D4AF37] ml-2" />
            </div>
            <span className="font-extrabold text-5xl tracking-tighter text-white drop-shadow-md">
              D
            </span>
          </div>

          {/* B */}
          <span className="font-extrabold text-5xl tracking-tighter bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] bg-clip-text text-transparent drop-shadow-[0_2px_10px_rgba(212,175,55,0.4)]">
            B
          </span>
        </div>

        {/* YOUR DIGITAL BUDDY */}
        <div className="flex items-center gap-1.5 text-xs tracking-[0.25em] font-semibold mt-1">
          <span className="text-white">YOUR</span>
          <span className="text-[#D4AF37] font-bold">DIGITAL</span>
          <span className="text-white">BUDDY</span>
        </div>

        {/* DESIGN • DEVELOP • GROW */}
        <div className="flex items-center gap-2 text-[10px] tracking-[0.2em] text-slate-400 font-medium mt-2">
          <span>DESIGN</span>
          <span className="text-[#D4AF37]">•</span>
          <span>DEVELOP</span>
          <span className="text-[#D4AF37]">•</span>
          <span>GROW</span>
        </div>

        {/* BY GAURAV */}
        <div className="flex items-center gap-2 text-[9px] tracking-[0.2em] text-slate-300 font-semibold mt-1.5">
          <div className="w-6 h-[1px] bg-gradient-to-r from-transparent to-[#D4AF37]" />
          <span>BY GAURAV</span>
          <div className="w-6 h-[1px] bg-gradient-to-l from-transparent to-[#D4AF37]" />
        </div>
      </div>
    );
  }

  if (variant === 'full') {
    return (
      <div className={`flex items-center gap-3 ${className}`}>
        {/* Icon Emblem */}
        <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-[#0D192E] border border-[#D4AF37]/40 shadow-[0_0_15px_rgba(212,175,55,0.25)]">
          <span className="font-black text-lg tracking-tighter bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] bg-clip-text text-transparent">
            Y
          </span>
          <span className="font-black text-lg tracking-tighter text-white -ml-0.5">
            D
          </span>
          <span className="font-black text-lg tracking-tighter bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] bg-clip-text text-transparent -ml-0.5">
            B
          </span>
        </div>

        {/* Title */}
        <div className="flex flex-col">
          <div className="flex items-center gap-1 text-sm font-extrabold tracking-wider">
            <span className="text-white">YOUR</span>
            <span className="text-[#D4AF37]">DIGITAL</span>
            <span className="text-white">BUDDY</span>
          </div>
          <span className="text-[10px] font-semibold text-slate-400 tracking-[0.15em]">
            ENTERPRISE AMMOS OS
          </span>
        </div>
      </div>
    );
  }

  // Compact Header / Sidebar variant
  return (
    <div className={`flex items-center gap-2.5 ${className}`}>
      {/* Emblem Badge */}
      <div className="relative flex items-center justify-center px-2.5 py-1 rounded-lg bg-gradient-to-b from-[#0D192E] to-[#050B14] border border-[#D4AF37]/40 shadow-[0_0_12px_rgba(212,175,55,0.2)]">
        <span className="font-black text-base tracking-tighter bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] bg-clip-text text-transparent">
          Y
        </span>
        <span className="font-black text-base tracking-tighter text-white">
          D
        </span>
        <span className="font-black text-base tracking-tighter bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] bg-clip-text text-transparent">
          B
        </span>
      </div>

      <div className="flex flex-col">
        <span className="text-xs font-black tracking-widest text-white leading-none">
          YDB <span className="text-[#D4AF37]">AMMOS</span>
        </span>
        <span className="text-[9px] font-semibold text-[#D4AF37]/90 tracking-wider mt-0.5">
          AI ENTERPRISE OS
        </span>
      </div>
    </div>
  );
};
