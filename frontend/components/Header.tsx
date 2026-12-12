'use client';

import React, { useState, useEffect } from 'react';
import { Search, Bell, Sparkles, Shield, ChevronDown, User, Zap, Terminal, LogOut, Menu } from 'lucide-react';
import { useToast } from './ToastContext';
import { CurrencySelector } from './CurrencySelector';
import { useAuth } from '../context/AuthContext';

interface HeaderProps {
  title?: string;
  onMenuClick?: () => void;
}

export const Header: React.FC<HeaderProps> = ({ title = 'Executive Overview', onMenuClick }) => {
  const [searchOpen, setSearchOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const { showToast } = useToast();
  const { user, logout } = useAuth();

  const userName = user?.full_name || 'Gaurav';
  const userEmail = user?.email || 'ceo@ydb.ai';
  const userRole = user?.role || 'CEO';
  const initial = userName.charAt(0).toUpperCase();

  const handleQuickAction = () => {
    showToast('Autonomous Pipeline Triggered', 'Level-4 AI Execution initialized by CEO', 'info');
  };

  const [isDemoMode, setIsDemoMode] = useState<boolean>(true);
  const [mounted, setMounted] = useState<boolean>(false);

  useEffect(() => {
    setMounted(true);
    const checkMode = () => {
      const saved = localStorage.getItem('ammos_app_mode');
      if (saved === 'LIVE') {
        setIsDemoMode(false);
      } else {
        setIsDemoMode(true);
      }
    };
    checkMode();
    window.addEventListener('ammos_mode_changed', checkMode);
    return () => window.removeEventListener('ammos_mode_changed', checkMode);
  }, []);

  const toggleMode = () => {
    const nextMode = isDemoMode ? 'LIVE' : 'DEMO';
    setIsDemoMode(!isDemoMode);
    localStorage.setItem('ammos_app_mode', nextMode);
    window.dispatchEvent(new Event('ammos_mode_changed'));
    showToast(
      `Switched to ${nextMode} MODE`,
      nextMode === 'DEMO' ? 'Showing representative sample scenario data' : 'Enforcing 100% live zero-data empty states',
      nextMode === 'DEMO' ? 'info' : 'warning'
    );
  };

  return (
    <header className="flex flex-wrap items-center justify-between gap-3 sm:gap-4 pb-4 border-b border-[#D4AF37]/15 w-full">
      {/* Title, Mobile Menu & Status */}
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="md:hidden p-2 rounded-xl bg-[#0F172A] border border-[#D4AF37]/30 text-[#D4AF37] hover:bg-[#D4AF37]/15 transition-all shrink-0 cursor-pointer shadow-[0_0_10px_rgba(212,175,55,0.1)]"
          aria-label="Open Mobile Navigation Menu"
          title="Open Navigation Menu"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex flex-col">
          <div className="flex flex-wrap items-center gap-2 sm:gap-3">
            <h1 className="text-xl sm:text-2xl font-black tracking-tight text-white drop-shadow-sm">
              {title}
            </h1>
            <span className="hidden sm:flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-[#D4AF37]/15 text-[#D4AF37] border border-[#D4AF37]/30 uppercase tracking-widest shadow-[0_0_10px_rgba(212,175,55,0.15)]">
              <Shield className="w-3 h-3 text-[#D4AF37]" /> Level 4 Gate Active
            </span>
            <button
              onClick={toggleMode}
              className={`flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-widest border transition-all cursor-pointer ${
                isDemoMode
                  ? 'bg-amber-500/20 text-amber-400 border-amber-500/40 hover:bg-amber-500/30'
                  : 'bg-emerald-500/20 text-emerald-400 border-emerald-500/40 hover:bg-emerald-500/30'
              }`}
              title="Click to toggle between DEMO MODE and LIVE MODE"
            >
              <span className={`w-1.5 h-1.5 rounded-full ${isDemoMode ? 'bg-amber-400 animate-pulse' : 'bg-emerald-400'}`} />
              {isDemoMode ? 'DEMO' : 'LIVE'}
            </button>
          </div>
          <p className="text-[11px] sm:text-xs text-slate-400 font-medium mt-0.5 hidden sm:block">
            AMMOS AI Agency • Real-Time Autonomous Operations & Financial Intelligence
          </p>
        </div>
      </div>


      {/* Right Action Toolbar */}
      <div className="flex items-center gap-3">
        {/* Quick Search */}
        <div className="relative hidden sm:flex items-center">
          <Search className="absolute left-3 w-4 h-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search AI agents, leads, proposals... (⌘K)"
            className="pl-9 pr-12 py-1.5 w-64 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-[#D4AF37] focus:ring-1 focus:ring-[#D4AF37] transition-all"
            onClick={() => setSearchOpen(true)}
          />
          <kbd className="absolute right-2.5 px-1.5 py-0.5 bg-[#1E293B] border border-slate-700 rounded text-[9px] font-mono text-slate-400">
            ⌘K
          </kbd>
        </div>

        {/* Currency Selector */}
        <CurrencySelector />

        {/* Quick Action Button */}
        <button
          onClick={handleQuickAction}
          className="btn btn-gold text-xs px-3.5 py-1.5 rounded-xl flex items-center gap-1.5 font-bold shadow-[0_0_15px_rgba(212,175,55,0.25)] hover:scale-[1.02] active:scale-95 cursor-pointer"
        >
          <Zap className="w-3.5 h-3.5 fill-navy-950" />
          <span>Quick Execute</span>
        </button>

        {/* Notifications Icon */}
        <button
          onClick={() => showToast('CEO Notifications', '3 Pending Level-4 approvals required', 'warning')}
          className="relative p-2 rounded-xl bg-[#0F172A] border border-[#D4AF37]/20 text-slate-300 hover:text-[#D4AF37] hover:border-[#D4AF37] transition-all cursor-pointer"
          title="Notifications"
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-[#D4AF37] ring-2 ring-[#08111F] animate-pulse" />
        </button>

        {/* Owner Profile Dropdown */}
        <div className="relative">
          <button
            onClick={() => setProfileOpen(!profileOpen)}
            className="flex items-center gap-2 pl-2 pr-3 py-1 rounded-xl bg-[#0F172A] border border-[#D4AF37]/25 hover:border-[#D4AF37] transition-all cursor-pointer"
          >
            <div className="w-6 h-6 rounded-full bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black text-[10px] flex items-center justify-center">
              {initial}
            </div>
            <div className="flex flex-col text-left">
              <span className="text-xs font-bold text-white leading-tight">{userName}</span>
              <span className="text-[9px] text-[#D4AF37] font-semibold">{userRole}</span>
            </div>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
          </button>

          {profileOpen && (
            <div className="absolute right-0 mt-2 w-52 bg-[#0D192E] border border-[#D4AF37]/30 rounded-xl shadow-2xl p-2 z-50 space-y-1">
              <div className="px-3 py-2 border-b border-[#D4AF37]/15">
                <p className="text-xs font-extrabold text-white">{userName}</p>
                <p className="text-[10px] text-[#D4AF37] truncate">{userEmail}</p>
              </div>
              <button
                className="w-full text-left px-3 py-1.5 text-xs text-slate-300 hover:bg-[#112240] hover:text-[#D4AF37] rounded-lg transition-colors flex items-center gap-2 cursor-pointer"
                onClick={() => setProfileOpen(false)}
              >
                <User className="w-3.5 h-3.5" /> Profile Settings
              </button>
              <button
                className="w-full text-left px-3 py-1.5 text-xs text-slate-300 hover:bg-[#112240] hover:text-[#D4AF37] rounded-lg transition-colors flex items-center gap-2 cursor-pointer"
                onClick={() => setProfileOpen(false)}
              >
                <Terminal className="w-3.5 h-3.5" /> API Keys & Secret
              </button>
              <div className="pt-1 border-t border-slate-800">
                <button
                  className="w-full text-left px-3 py-1.5 text-xs text-red-400 hover:bg-red-500/10 rounded-lg transition-colors flex items-center gap-2 font-bold cursor-pointer"
                  onClick={() => {
                    setProfileOpen(false);
                    logout();
                  }}
                >
                  <LogOut className="w-3.5 h-3.5" /> Sign Out
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};

