'use client';

import React from 'react';
import { YdbLogo } from '../components/YdbLogo';
import { AlertTriangle, RefreshCw, Home } from 'lucide-react';
import Link from 'next/link';

export default function GlobalErrorPage({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="min-h-screen w-full bg-[#08111F] flex flex-col justify-center items-center p-4 selection:bg-[#D4AF37] selection:text-navy-950">
      <div className="w-full max-w-md bg-[#0D192E]/90 backdrop-blur-2xl border border-red-500/30 rounded-3xl p-8 shadow-[0_0_50px_rgba(239,68,68,0.15)] text-center space-y-6">
        <YdbLogo variant="full" className="mx-auto" />

        <div className="space-y-2">
          <div className="inline-flex p-3 rounded-2xl bg-red-500/15 text-red-400 border border-red-500/30">
            <AlertTriangle className="w-8 h-8" />
          </div>
          <h1 className="text-3xl font-black text-white tracking-tight">500</h1>
          <h2 className="text-sm font-extrabold text-red-400 uppercase tracking-wider">System Runtime Error</h2>
          <p className="text-xs text-slate-400 font-medium leading-relaxed">
            An unexpected error occurred during execution. System telemetry has logged this event.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => reset()}
            className="w-1/2 py-3 px-3 rounded-xl bg-slate-800 text-white font-bold text-xs flex items-center justify-center gap-1.5 hover:bg-slate-700 transition-colors"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Recover Session
          </button>
          <Link
            href="/dashboard"
            className="w-1/2 py-3 px-3 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black text-xs uppercase flex items-center justify-center gap-1.5 shadow-[0_0_15px_rgba(212,175,55,0.25)] hover:scale-105 transition-all"
          >
            <Home className="w-3.5 h-3.5" /> CEO Command
          </Link>
        </div>
      </div>
    </div>
  );
}
