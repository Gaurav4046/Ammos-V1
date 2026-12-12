'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Search, LayoutDashboard, Target, ShoppingBag, Users, FileText, Play, Rocket, DollarSign, BarChart3, Settings, Bot, Clock, Bell, X, ShieldAlert } from 'lucide-react';

interface CommandItem {
  id: string;
  title: string;
  category: string;
  path: string;
  icon: any;
}

const commands: CommandItem[] = [
  { id: 'ceo', title: 'CEO Brain Command Center', category: 'Dashboards', path: '/ceo-command', icon: LayoutDashboard },
  { id: 'dashboard', title: 'CEO Unified Overview', category: 'Dashboards', path: '/dashboard', icon: LayoutDashboard },
  { id: 'acq', title: 'Acquisition Machine', category: 'Operations', path: '/acquisition', icon: Target },
  { id: 'mkt', title: 'Capability Marketplace', category: 'Store', path: '/marketplace', icon: ShoppingBag },
  { id: 'crm', title: 'CRM & Pipeline', category: 'Operations', path: '/crm', icon: Users },
  { id: 'revops', title: 'RevOps & Pricing Engine', category: 'Operations', path: '/revops', icon: DollarSign },
  { id: 'proposals', title: 'AI Proposal Generator', category: 'Sales', path: '/proposals', icon: FileText },
  { id: 'execution', title: 'Autonomous Execution Runner', category: 'Engine', path: '/execution', icon: Play },
  { id: 'delivery', title: 'Delivery & QA Center', category: 'Operations', path: '/delivery', icon: Rocket },
  { id: 'revenue', title: 'Executive Revenue & Ledger', category: 'Finance', path: '/revenue', icon: DollarSign },
  { id: 'analytics', title: 'Business Intelligence Analytics', category: 'Insights', path: '/analytics', icon: BarChart3 },
  { id: 'settings', title: 'System Settings & Config', category: 'System', path: '/settings', icon: Settings },
  { id: 'ai-ops', title: 'AI Ops & Agent Monitor', category: 'Engine', path: '/ai-ops', icon: Bot },
  { id: 'timeline', title: 'Activity Audit Stream', category: 'Audit', path: '/timeline', icon: Clock },
  { id: 'notifications', title: 'Notification Center & Approvals', category: 'System', path: '/notifications', icon: Bell },
  { id: 'approvals', title: 'Level-4 Gate Approvals', category: 'Security', path: '/approvals', icon: ShieldAlert },
];

export const CommandPalette: React.FC<{ isOpen: boolean; onClose: () => void }> = ({ isOpen, onClose }) => {
  const [query, setQuery] = useState('');
  const router = useRouter();

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        isOpen ? onClose() : null;
      }
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const filtered = commands.filter((c) =>
    c.title.toLowerCase().includes(query.toLowerCase()) ||
    c.category.toLowerCase().includes(query.toLowerCase())
  );

  const handleSelect = (path: string) => {
    router.push(path);
    onClose();
  };

  return (
    <div
      className="fixed inset-0 bg-navy-950/80 backdrop-blur-md z-50 flex items-start justify-center pt-24 px-4"
      onClick={onClose}
    >
      <div
        className="w-full max-w-xl bg-[#0D192E] border border-[#D4AF37]/40 rounded-2xl shadow-2xl overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Search Header */}
        <div className="flex items-center gap-3 px-4 py-3.5 border-b border-[#D4AF37]/20 bg-[#08111F]">
          <Search className="w-5 h-5 text-[#D4AF37]" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type a command or search page... (e.g. CRM, Revenue, AI Ops)"
            autoFocus
            className="w-full bg-transparent text-sm text-white placeholder-slate-400 focus:outline-none"
          />
          <button
            onClick={onClose}
            className="p-1 text-slate-400 hover:text-white rounded-lg hover:bg-[#112240] transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Results List */}
        <div className="max-h-80 overflow-y-auto p-2 space-y-1 custom-scrollbar">
          {filtered.length === 0 ? (
            <div className="p-6 text-center text-xs text-slate-400">
              No matching commands found.
            </div>
          ) : (
            filtered.map((item) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.id}
                  onClick={() => handleSelect(item.path)}
                  className="flex items-center justify-between px-3.5 py-2.5 rounded-xl cursor-pointer hover:bg-[#112240] transition-colors group"
                >
                  <div className="flex items-center gap-3">
                    <Icon className="w-4 h-4 text-[#D4AF37] group-hover:scale-110 transition-transform" />
                    <span className="text-xs font-semibold text-white">{item.title}</span>
                  </div>
                  <span className="badge badge-gold text-[9px] uppercase">
                    {item.category}
                  </span>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
};
