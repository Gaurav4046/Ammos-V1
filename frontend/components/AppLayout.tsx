'use client';

import React, { useState } from 'react';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { ThemeProvider } from './ThemeProvider';
import { ToastProvider } from './ToastContext';
import { CommandPalette } from './CommandPalette';
import { useAuth } from '../context/AuthContext';

export const AppLayout: React.FC<{ children: React.ReactNode; title?: string }> = ({ children, title }) => {
  const [cmdOpen, setCmdOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen w-full bg-[#08111F] flex flex-col justify-center items-center p-4">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-10 h-10 border-2 border-[#D4AF37] border-t-transparent rounded-full animate-spin shadow-[0_0_15px_rgba(212,175,55,0.3)]" />
          <p className="text-xs font-bold text-slate-300 tracking-wider">
            Initializing AMMOS Security Context...
          </p>
        </div>
      </div>
    );
  }

  if (!user) {
    return null;
  }

  return (
    <ThemeProvider>
      <ToastProvider>
        <div className="flex min-h-screen w-full bg-[#08111F] selection:bg-[#D4AF37] selection:text-navy-950">
          <Sidebar mobileOpen={mobileMenuOpen} onMobileClose={() => setMobileMenuOpen(false)} />
          <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
            <main className="flex-1 overflow-y-auto p-3 sm:p-5 md:p-8 space-y-4 sm:space-y-6">
              <Header title={title} onMenuClick={() => setMobileMenuOpen(true)} />
              {children}
            </main>
          </div>
          <CommandPalette isOpen={cmdOpen} onClose={() => setCmdOpen(false)} />
        </div>
      </ToastProvider>
    </ThemeProvider>
  );
};



