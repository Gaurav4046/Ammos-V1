'use client';

import React, { useState } from 'react';
import { YdbLogo } from '../../components/YdbLogo';
import { useAuth } from '../../context/AuthContext';
import { useRouter } from 'next/navigation';
import { getBackendHost } from '../../utils/apiHost';
import { ShieldCheck, User, Lock, Building, Mail, Globe, ArrowRight, CheckCircle2, Sparkles, KeyRound } from 'lucide-react';

export default function SetupWizardPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  // Step 1: Profile & Company
  const [ceoName, setCeoName] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [email, setEmail] = useState('');

  // Step 2: Credentials
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [recoveryEmail, setRecoveryEmail] = useState('');

  // Step 3: Localization
  const [timezone, setTimezone] = useState('America/New_York');
  const [currency, setCurrency] = useState('USD');
  const [country, setCountry] = useState('United States');
  const [language, setLanguage] = useState('English');

  const handleNextStep1 = (e: React.FormEvent) => {
    e.preventDefault();
    if (!ceoName || !companyName || !email) {
      setErrorMsg('Please fill in all required fields.');
      return;
    }
    setErrorMsg('');
    setStep(2);
  };

  const handleNextStep2 = (e: React.FormEvent) => {
    e.preventDefault();
    if (password.length < 8) {
      setErrorMsg('Password must be at least 8 characters long.');
      return;
    }
    if (password !== confirmPassword) {
      setErrorMsg('Passwords do not match.');
      return;
    }
    setErrorMsg('');
    setStep(3);
  };

  const handleFinalSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg('');

    try {
      const res = await fetch(`${getBackendHost()}/api/v1/auth/setup`, {

        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ceo_name: ceoName,
          company_name: companyName,
          email,
          password,
          recovery_email: recoveryEmail || email,
          timezone,
          currency,
          country,
          language,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        localStorage.setItem('ammos_auth_token', data.access_token);
        localStorage.setItem('ammos_user', JSON.stringify(data.user));
        router.push('/dashboard');
      } else {
        const errPayload = await res.json().catch(() => ({}));
        setErrorMsg(errPayload.message || errPayload.detail || 'System initialization failed or is already locked.');
      }
    } catch {
      setErrorMsg('Unable to reach backend API to complete CEO setup. Ensure the backend server is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen w-full bg-[#08111F] flex flex-col justify-center items-center p-4 relative overflow-hidden selection:bg-[#D4AF37] selection:text-navy-950">
      
      {/* Background Ambient Glows */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[700px] h-[500px] bg-gradient-to-tr from-[#D4AF37]/15 via-[#0F172A]/50 to-cyan-500/10 blur-[130px] rounded-full pointer-events-none" />

      {/* Main Wizard Card */}
      <div className="w-full max-w-xl bg-[#0D192E]/90 backdrop-blur-2xl border border-[#D4AF37]/40 rounded-3xl p-6 sm:p-10 shadow-[0_0_60px_rgba(212,175,55,0.15)] relative z-10 space-y-6">
        
        {/* Header / Logo */}
        <div className="flex flex-col items-center text-center space-y-3">
          <YdbLogo variant="full" />
          <div className="space-y-1 mt-2">
            <span className="px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest bg-[#D4AF37]/15 text-[#D4AF37] border border-[#D4AF37]/30">
              First Run Experience Setup
            </span>
            <h1 className="text-xl sm:text-2xl font-black text-white tracking-tight">
              AMMOS Autonomous Agency Initialization
            </h1>
            <p className="text-xs text-slate-400 font-medium">
              Configure primary CEO Owner identity, encryption credentials, and platform localization.
            </p>
          </div>
        </div>

        {/* Step Progress Bar */}
        <div className="flex items-center justify-between px-4 py-2 bg-[#0F172A] rounded-2xl border border-[#D4AF37]/20 text-xs">
          <div className={`flex items-center gap-1.5 font-bold ${step >= 1 ? 'text-[#D4AF37]' : 'text-slate-500'}`}>
            <span className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] ${step >= 1 ? 'bg-[#D4AF37] text-navy-950' : 'bg-slate-800 text-slate-400'}`}>1</span>
            <span>CEO & Company</span>
          </div>
          <div className="w-8 h-[1px] bg-slate-800" />
          <div className={`flex items-center gap-1.5 font-bold ${step >= 2 ? 'text-[#D4AF37]' : 'text-slate-500'}`}>
            <span className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] ${step >= 2 ? 'bg-[#D4AF37] text-navy-950' : 'bg-slate-800 text-slate-400'}`}>2</span>
            <span>Security & Keys</span>
          </div>
          <div className="w-8 h-[1px] bg-slate-800" />
          <div className={`flex items-center gap-1.5 font-bold ${step >= 3 ? 'text-[#D4AF37]' : 'text-slate-500'}`}>
            <span className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] ${step >= 3 ? 'bg-[#D4AF37] text-navy-950' : 'bg-slate-800 text-slate-400'}`}>3</span>
            <span>Localization</span>
          </div>
        </div>

        {errorMsg && (
          <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs font-medium flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-red-400 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* STEP 1: CEO & Company */}
        {step === 1 && (
          <form onSubmit={handleNextStep1} className="space-y-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-bold text-slate-300 flex items-center gap-1.5">
                <User className="w-3.5 h-3.5 text-[#D4AF37]" /> CEO Full Name
              </label>
              <input
                type="text"
                required
                value={ceoName}
                onChange={(e) => setCeoName(e.target.value)}
                placeholder="e.g. Gaurav Sharma"
                className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37]"
              />
            </div>

            <div className="space-y-1.5">
              <label className="font-bold text-slate-300 flex items-center gap-1.5">
                <Building className="w-3.5 h-3.5 text-[#D4AF37]" /> AI Agency / Company Name
              </label>
              <input
                type="text"
                required
                value={companyName}
                onChange={(e) => setCompanyName(e.target.value)}
                placeholder="e.g. YDB AI Digital Solutions"
                className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37]"
              />
            </div>

            <div className="space-y-1.5">
              <label className="font-bold text-slate-300 flex items-center gap-1.5">
                <Mail className="w-3.5 h-3.5 text-[#D4AF37]" /> Primary Executive Work Email
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="ceo@yourdomain.com"
                className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] font-mono"
              />
            </div>

            <button
              type="submit"
              className="w-full py-3 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black uppercase tracking-widest flex items-center justify-center gap-2 hover:scale-[1.01] transition-all cursor-pointer"
            >
              <span>Continue to Security Setup</span>
              <ArrowRight className="w-4 h-4 stroke-[3]" />
            </button>
          </form>
        )}

        {/* STEP 2: Security & Encryption Credentials */}
        {step === 2 && (
          <form onSubmit={handleNextStep2} className="space-y-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-bold text-slate-300 flex items-center gap-1.5">
                <Lock className="w-3.5 h-3.5 text-[#D4AF37]" /> CEO Master Account Password
              </label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••••••"
                className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] font-mono"
              />
            </div>

            <div className="space-y-1.5">
              <label className="font-bold text-slate-300 flex items-center gap-1.5">
                <KeyRound className="w-3.5 h-3.5 text-[#D4AF37]" /> Confirm Password
              </label>
              <input
                type="password"
                required
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="••••••••••••"
                className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] font-mono"
              />
            </div>

            <div className="space-y-1.5">
              <label className="font-bold text-slate-300 flex items-center gap-1.5">
                <Mail className="w-3.5 h-3.5 text-[#D4AF37]" /> Recovery Email (Optional)
              </label>
              <input
                type="email"
                value={recoveryEmail}
                onChange={(e) => setRecoveryEmail(e.target.value)}
                placeholder="recovery@domain.com"
                className="w-full px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] font-mono"
              />
            </div>

            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="w-1/3 py-3 rounded-xl bg-[#0F172A] border border-slate-700 text-slate-300 font-bold"
              >
                Back
              </button>
              <button
                type="submit"
                className="w-2/3 py-3 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black uppercase tracking-widest flex items-center justify-center gap-2 hover:scale-[1.01] transition-all cursor-pointer"
              >
                <span>Continue to Regional Settings</span>
                <ArrowRight className="w-4 h-4 stroke-[3]" />
              </button>
            </div>
          </form>
        )}

        {/* STEP 3: Localization & Currency */}
        {step === 3 && (
          <form onSubmit={handleFinalSubmit} className="space-y-4 text-xs">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="font-bold text-slate-300">Base Currency</label>
                <select
                  value={currency}
                  onChange={(e) => setCurrency(e.target.value)}
                  className="w-full mt-1 px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white"
                >
                  <option value="USD">USD ($ United States)</option>
                  <option value="EUR">EUR (€ Europe)</option>
                  <option value="GBP">GBP (£ United Kingdom)</option>
                  <option value="INR">INR (₹ India)</option>
                  <option value="AED">AED (Dh UAE)</option>
                </select>
              </div>

              <div>
                <label className="font-bold text-slate-300">Timezone</label>
                <select
                  value={timezone}
                  onChange={(e) => setTimezone(e.target.value)}
                  className="w-full mt-1 px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white"
                >
                  <option value="America/New_York">Eastern Time (US & Canada)</option>
                  <option value="Europe/London">London (GMT)</option>
                  <option value="Asia/Kolkata">India (IST +5:30)</option>
                  <option value="Asia/Dubai">Dubai (GST +4:00)</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="font-bold text-slate-300">Country</label>
                <input
                  type="text"
                  value={country}
                  onChange={(e) => setCountry(e.target.value)}
                  className="w-full mt-1 px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white"
                />
              </div>

              <div>
                <label className="font-bold text-slate-300">Interface Language</label>
                <input
                  type="text"
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="w-full mt-1 px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white"
                />
              </div>
            </div>

            <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-[11px] font-semibold flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
              <span>Ready to initialize encrypted PBKDF2 CEO master credentials.</span>
            </div>

            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => setStep(2)}
                className="w-1/3 py-3 rounded-xl bg-[#0F172A] border border-slate-700 text-slate-300 font-bold"
              >
                Back
              </button>
              <button
                type="submit"
                disabled={loading}
                className="w-2/3 py-3 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black uppercase tracking-widest flex items-center justify-center gap-2 hover:scale-[1.01] transition-all cursor-pointer"
              >
                {loading ? (
                  <span>Encrypting CEO Credentials...</span>
                ) : (
                  <>
                    <span>Initialize AMMOS Platform</span>
                    <Sparkles className="w-4 h-4 fill-navy-950" />
                  </>
                )}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
