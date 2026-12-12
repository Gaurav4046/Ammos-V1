'use client';

import React from 'react';
import Link from 'next/link';
import { YdbLogo } from '../components/YdbLogo';
import { ShieldAlert, ArrowLeft, Home } from 'lucide-react';

export default function NotFound() {
  return (
    <div className="min-h-screen w-full bg-[#08111F] flex flex-col justify-center items-center p-4 selection:bg-[#D4AF37] selection:text-navy-950">
      <div className="w-full max-w-md bg-[#0D192E]/90 backdrop-blur-2xl border border-[#D4AF37]/30 rounded-3xl p-8 shadow-[0_0_50px_rgba(212,175,55,0.15)] text-center space-y-6">
        <YdbLogo variant="full" className="mx-auto" />

        <div className="space-y-2">
          <div className="inline-flex p-3 rounded-2xl bg-[#D4AF37]/15 text-[#D4AF37] border border-[#D4AF37]/30">
            <ShieldAlert className="w-8 h-8" />
          </div>
          <h1 className="text-4xl font-black text-white tracking-tight">404</h1>
          <h2 className="text-sm font-extrabold text-[#D4AF37] uppercase tracking-wider">Page Not Found</h2>
          <p className="text-xs text-slate-400 font-medium leading-relaxed">
            The requested executive route or resource does not exist or has been relocated by the system.
          </p>
        </div>

        <Link
          href="/dashboard"
          className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black text-xs uppercase tracking-widest flex items-center justify-center gap-2 shadow-[0_0_20px_rgba(212,175,55,0.3)] hover:scale-[1.02] active:scale-95 transition-all"
        >
          <Home className="w-4 h-4" /> Return to CEO Command Overview
        </Link>
      </div>
    </div>
  );
}
