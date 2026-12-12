'use client';

import React, { useState } from 'react';
import { YdbLogo } from '../../components/YdbLogo';
import { useAuth } from '../../context/AuthContext';
import { Lock, Mail, Key, ShieldCheck, ArrowRight, Sparkles, CheckCircle2, UserCheck, Shield } from 'lucide-react';

export default function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg('');

    try {
      const success = await login(email, password, rememberMe);
      if (!success) {
        setErrorMsg('Invalid email or password. Please check your credentials.');
      }
    } catch {
      setErrorMsg('Authentication failed. Please verify system connection.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen w-full bg-[#08111F] flex flex-col justify-center items-center p-4 relative overflow-hidden selection:bg-[#D4AF37] selection:text-navy-950">
      {/* Background Ambient Glows */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] bg-gradient-to-tr from-[#D4AF37]/10 via-[#0F172A]/40 to-cyan-500/10 blur-[120px] rounded-full pointer-events-none" />
      <div className="absolute bottom-10 left-10 w-80 h-80 bg-blue-600/10 blur-[100px] rounded-full pointer-events-none" />

      {/* Main Login Box */}
      <div className="w-full max-w-md bg-[#0D192E]/90 backdrop-blur-2xl border border-[#D4AF37]/30 rounded-2xl p-6 sm:p-8 shadow-[0_0_50px_rgba(212,175,55,0.15)] relative z-10 space-y-6">
        
        {/* Header / Logo */}
        <div className="flex flex-col items-center text-center space-y-3">
          <YdbLogo variant="full" />
          <div className="space-y-1 mt-2">
            <h1 className="text-xl font-extrabold text-white tracking-tight flex items-center justify-center gap-2">
              <ShieldCheck className="w-5 h-5 text-[#D4AF37]" />
              Executive Command Center Sign In
            </h1>
            <p className="text-xs text-slate-400 font-medium">
              Autonomous AI Money Machine OS • YDB AI Platform v2.0
            </p>
          </div>
        </div>

        {/* Error Alert */}
        {errorMsg && (
          <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs font-medium flex items-center gap-2">
            <Shield className="w-4 h-4 text-red-400 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* Credentials Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1.5">
            <label className="text-xs font-bold text-slate-300 tracking-wide flex items-center gap-1.5">
              <Mail className="w-3.5 h-3.5 text-[#D4AF37]" />
              Work Email Address
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              placeholder="ceo@ydb.ai"
              className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] focus:ring-1 focus:ring-[#D4AF37] transition-all font-mono"
            />
          </div>

          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label className="text-xs font-bold text-slate-300 tracking-wide flex items-center gap-1.5">
                <Lock className="w-3.5 h-3.5 text-[#D4AF37]" />
                Account Password
              </label>
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="text-[11px] text-[#D4AF37] hover:underline font-semibold"
              >
                {showPassword ? 'Hide' : 'Show'}
              </button>
            </div>
            <input
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              placeholder="••••••••••••"
              className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] focus:ring-1 focus:ring-[#D4AF37] transition-all font-mono"
            />
          </div>

          {/* Options: Remember Me & Security Status */}
          <div className="flex items-center justify-between text-xs py-1">
            <label className="flex items-center gap-2 text-slate-300 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
                className="w-4 h-4 rounded border-slate-700 bg-[#0F172A] text-[#D4AF37] focus:ring-[#D4AF37] focus:ring-offset-0 cursor-pointer"
              />
              <span className="font-semibold text-slate-300">Remember session (7 days)</span>
            </label>
            <span className="text-[10px] text-emerald-400 font-bold flex items-center gap-1">
              <CheckCircle2 className="w-3 h-3" /> Encrypted JWT
            </span>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black text-xs uppercase tracking-widest flex items-center justify-center gap-2 shadow-[0_0_20px_rgba(212,175,55,0.3)] hover:scale-[1.01] active:scale-95 transition-all disabled:opacity-50 cursor-pointer"
          >
            {loading ? (
              <span>Authenticating Session...</span>
            ) : (
              <>
                <span>Authenticate & Access Dashboard</span>
                <ArrowRight className="w-4 h-4 stroke-[3]" />
              </>
            )}
          </button>
        </form>

        {/* Footer Security Badge */}
        <div className="pt-2 border-t border-slate-800 text-center">
          <p className="text-[10px] text-slate-500 font-medium">
            Protected by Level-4 RBAC Gate • System ID: <span className="font-mono text-slate-400">AMMOS-SEC-2026</span>
          </p>
        </div>
      </div>
    </div>
  );
}
