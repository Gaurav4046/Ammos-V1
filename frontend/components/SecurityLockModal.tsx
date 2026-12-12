'use client';

import React, { useState } from 'react';
import { ShieldAlert, KeyRound, Lock, CheckCircle, AlertCircle, X } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

interface SecurityLockModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
  title?: string;
  description?: string;
}

export const SecurityLockModal: React.FC<SecurityLockModalProps> = ({
  isOpen,
  onClose,
  onSuccess,
  title = 'CEO Step-Up Security Re-Authentication Required',
  description = 'Modifying system secrets, API keys, environment config, or critical files requires CEO Authorization.',
}) => {
  const { verifyCEOPin } = useAuth();
  const [pin, setPin] = useState('');
  const [errorMsg, setErrorMsg] = useState('');
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg('');

    try {
      const isValid = await verifyCEOPin(pin);
      if (isValid) {
        onSuccess();
        setPin('');
        onClose();
      } else {
        setErrorMsg('Invalid CEO Security PIN or Password. (Hint: 2026 or CEO password)');
      }
    } catch {
      setErrorMsg('Security verification error. Access denied.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-navy-950/80 backdrop-blur-md p-4 selection:bg-[#D4AF37] selection:text-navy-950">
      <div className="w-full max-w-md bg-[#0D192E] border border-[#D4AF37]/40 rounded-2xl p-6 shadow-[0_0_50px_rgba(212,175,55,0.2)] relative space-y-5 animate-in fade-in zoom-in duration-200">
        
        {/* Close Button */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-slate-400 hover:text-white p-1 rounded-lg hover:bg-slate-800 transition-colors"
        >
          <X className="w-4 h-4" />
        </button>

        {/* Security Badge Header */}
        <div className="flex items-center gap-3 border-b border-[#D4AF37]/20 pb-4">
          <div className="p-3 rounded-xl bg-[#D4AF37]/15 text-[#D4AF37] border border-[#D4AF37]/30 shadow-[0_0_15px_rgba(212,175,55,0.2)]">
            <ShieldAlert className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-base font-extrabold text-white leading-snug">{title}</h3>
            <p className="text-xs text-amber-400 font-semibold mt-0.5">CEO Level-4 RBAC Protection</p>
          </div>
        </div>

        <p className="text-xs text-slate-300 font-medium leading-relaxed">
          {description}
        </p>

        {errorMsg && (
          <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1.5">
            <label className="text-xs font-bold text-slate-300 tracking-wide flex items-center gap-1.5">
              <KeyRound className="w-3.5 h-3.5 text-[#D4AF37]" />
              Enter CEO Security PIN / Password
            </label>
            <input
              type="password"
              value={pin}
              onChange={(e) => setPin(e.target.value)}
              required
              autoFocus
              placeholder="Enter PIN (Default: 2026)"
              className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/30 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] focus:ring-1 focus:ring-[#D4AF37] font-mono tracking-widest"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl bg-[#0F172A] border border-slate-700 text-xs font-bold text-slate-300 hover:bg-slate-800 transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-5 py-2 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-extrabold text-xs uppercase tracking-wider flex items-center gap-1.5 shadow-[0_0_15px_rgba(212,175,55,0.3)] hover:scale-[1.02] active:scale-95 transition-all"
            >
              {loading ? (
                <span>Verifying...</span>
              ) : (
                <>
                  <Lock className="w-3.5 h-3.5 stroke-[2.5]" />
                  <span>Authenticate & Unlock</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
