'use client';

import React from 'react';
import { Bell, ArrowRight, X, ShieldAlert, CheckCircle2, Clock } from 'lucide-react';
import Link from 'next/link';

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  timestamp: string;
  type: 'approval' | 'system' | 'warning' | 'success';
  link?: string;
}

const mockNotifications: NotificationItem[] = [
  {
    id: 'n1',
    title: 'AMMOS Platform Ready',
    message: 'All 19 departments and AI agent networks initialized for live production operations.',
    timestamp: 'Just now',
    type: 'system',
  },
];

export const NotificationCenter: React.FC<{ isOpen: boolean; onClose: () => void }> = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 bg-navy-950/80 backdrop-blur-md z-50 flex justify-end transition-opacity"
      onClick={onClose}
    >
      <div
        className="w-full max-w-md h-full bg-[#0D192E] border-l border-[#D4AF37]/30 shadow-2xl flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="p-4 border-b border-[#D4AF37]/20 flex items-center justify-between bg-[#08111F]">
          <div className="flex items-center gap-2">
            <Bell className="w-5 h-5 text-[#D4AF37] drop-shadow-[0_0_8px_#D4AF37]" />
            <h3 className="text-sm font-extrabold text-white">CEO Notification Center</h3>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-[#112240] text-slate-400 hover:text-white transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-4 space-y-3 custom-scrollbar">
          {mockNotifications.map((item) => (
            <div
              key={item.id}
              className="glass-card hover:border-[#D4AF37]/50 flex flex-col gap-2 p-3.5"
            >
              <div className="flex items-center justify-between">
                <span
                  className={`badge ${
                    item.type === 'approval'
                      ? 'badge-gold'
                      : item.type === 'warning'
                      ? 'badge-warning'
                      : 'badge-success'
                  }`}
                >
                  {item.type}
                </span>
                <span className="text-[10px] text-slate-400 flex items-center gap-1">
                  <Clock className="w-3 h-3" /> {item.timestamp}
                </span>
              </div>
              <h4 className="text-xs font-bold text-white leading-snug">{item.title}</h4>
              <p className="text-xs text-slate-400 leading-relaxed">{item.message}</p>
              {item.link && (
                <Link
                  href={item.link}
                  onClick={onClose}
                  className="btn btn-secondary text-xs px-3 py-1 self-start mt-1"
                >
                  Review Action <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
