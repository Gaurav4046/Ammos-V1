import React, { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { YdbLogo } from './YdbLogo';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  Brain,
  DollarSign,
  TrendingUp,
  Users,
  Target,
  Truck,
  Code2,
  BarChart3,
  ShoppingBag,
  Bell,
  History,
  Cpu,
  ShieldCheck,
  Settings,
  CreditCard,
  ChevronLeft,
  ChevronRight,
  X,
  LogOut,
} from 'lucide-react';

interface NavItem {
  label: string;
  href: string;
  icon: React.ElementType;
  badge?: string;
}

interface NavGroup {
  groupName: string;
  items: NavItem[];
}

export interface SidebarProps {
  mobileOpen?: boolean;
  onMobileClose?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ mobileOpen = false, onMobileClose }) => {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);
  const { user, logout } = useAuth();

  const userName = user?.full_name || 'Gaurav';
  const initial = userName.charAt(0).toUpperCase();

  const navGroups: NavGroup[] = [
    {
      groupName: 'EXECUTIVE',
      items: [
        { label: 'CEO Overview', href: '/dashboard', icon: LayoutDashboard },
        { label: 'Brain Command', href: '/ceo-command', icon: Brain, badge: 'AI Gate' },
        { label: 'Revenue Engine', href: '/revenue', icon: DollarSign },
        { label: 'RevOps & Pricing', href: '/revops', icon: TrendingUp },
      ],
    },
    {
      groupName: 'OPERATIONS',
      items: [
        { label: 'CRM & Pipeline', href: '/crm', icon: Users },
        { label: 'Acquisition Engine', href: '/acquisition', icon: Target },
        { label: 'Delivery Pipeline', href: '/delivery', icon: Truck },
        { label: 'Code Execution', href: '/execution', icon: Code2 },
      ],
    },
    {
      groupName: 'INTELLIGENCE',
      items: [
        { label: 'Analytics & ROI', href: '/analytics', icon: BarChart3 },
        { label: 'Agency Catalog', href: '/marketplace', icon: ShoppingBag },
        { label: 'CEO Alert Center', href: '/notifications', icon: Bell, badge: '3' },
        { label: 'Audit Timeline', href: '/timeline', icon: History },
      ],
    },
    {
      groupName: 'SYSTEM RUNTIME',
      items: [
        { label: 'AI Ops & Fleet', href: '/ai-ops', icon: Cpu },
        { label: 'Subscription Center', href: '/subscriptions', icon: CreditCard, badge: 'SaaS' },
        { label: 'Repository Health', href: '/repository-health', icon: ShieldCheck, badge: 'Audit' },
        { label: 'Storage Manager', href: '/storage', icon: CreditCard, badge: '15GB' },
        { label: 'Gate Approvals', href: '/approvals', icon: ShieldCheck, badge: 'Req' },
        { label: 'System Settings', href: '/settings', icon: Settings },
      ],
    },
  ];

  const handleLinkClick = () => {
    if (onMobileClose) {
      onMobileClose();
    }
  };

  const renderNavContent = (isMobileView: boolean = false) => (
    <>
      <div className="flex flex-col overflow-hidden">
        {/* Brand Header */}
        <div className="flex items-center justify-between p-4 border-b border-[#D4AF37]/15">
          {!collapsed || isMobileView ? (
            <YdbLogo variant="compact" />
          ) : (
            <div className="mx-auto">
              <YdbLogo variant="compact" className="scale-90" />
            </div>
          )}

          {isMobileView ? (
            <button
              onClick={onMobileClose}
              className="p-1.5 rounded-lg bg-[#0F172A] border border-[#D4AF37]/30 text-[#D4AF37] hover:bg-[#D4AF37]/20 transition-all cursor-pointer"
              title="Close Mobile Navigation"
            >
              <X className="w-5 h-5" />
            </button>
          ) : (
            <button
              onClick={() => setCollapsed(!collapsed)}
              className="hidden md:flex items-center justify-center w-7 h-7 rounded-lg bg-[#0F172A] border border-[#D4AF37]/30 text-[#D4AF37] hover:bg-[#D4AF37]/20 transition-all cursor-pointer"
              title={collapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
            >
              {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
            </button>
          )}
        </div>

        {/* Navigation Items */}
        <div className="flex-1 overflow-y-auto px-3 py-4 space-y-5 custom-scrollbar">
          {navGroups.map((group, gIdx) => (
            <div key={gIdx} className="space-y-1">
              {(!collapsed || isMobileView) && (
                <div className="px-3 text-[10px] font-bold tracking-widest text-[#D4AF37]/80 uppercase mb-2">
                  {group.groupName}
                </div>
              )}

              {group.items.map((item) => {
                const isActive = pathname === item.href || (pathname === '/' && item.href === '/dashboard');
                const Icon = item.icon;

                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={handleLinkClick}
                    className={`group relative flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium text-xs transition-all duration-200 ${
                      isActive
                        ? 'bg-gradient-to-r from-[#D4AF37]/20 to-transparent text-[#D4AF37] border-l-4 border-[#D4AF37] shadow-[0_0_15px_rgba(212,175,55,0.15)] font-semibold'
                        : 'text-slate-400 hover:text-slate-100 hover:bg-[#112240]/60'
                    } ${collapsed && !isMobileView ? 'justify-center px-0' : ''}`}
                  >
                    <Icon
                      className={`w-4 h-4 transition-colors shrink-0 ${
                        isActive ? 'text-[#D4AF37] drop-shadow-[0_0_6px_#D4AF37]' : 'text-slate-400 group-hover:text-slate-200'
                      }`}
                    />

                    {(!collapsed || isMobileView) && (
                      <span className="flex-1 truncate tracking-wide">{item.label}</span>
                    )}

                    {(!collapsed || isMobileView) && item.badge && (
                      <span
                        className={`text-[9px] font-extrabold px-1.5 py-0.5 rounded-md shrink-0 ${
                          isActive
                            ? 'bg-[#D4AF37] text-navy-950'
                            : 'bg-[#D4AF37]/15 text-[#D4AF37] border border-[#D4AF37]/30'
                        }`}
                      >
                        {item.badge}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          ))}
        </div>
      </div>

      {/* Footer Profile Preview & Logout */}
      <div className="p-3 border-t border-[#D4AF37]/15 bg-[#08111F]/60 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="relative flex items-center justify-center w-8 h-8 rounded-full bg-gradient-to-br from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black text-xs shadow-[0_0_10px_rgba(212,175,55,0.3)] shrink-0">
            {initial}
            <span className="absolute bottom-0 right-0 w-2.5 h-2.5 rounded-full bg-emerald-400 border-2 border-navy-950" />
          </div>

          {(!collapsed || isMobileView) && (
            <div className="flex flex-col min-w-0">
              <span className="text-xs font-extrabold text-white truncate">{userName}</span>
              <span className="text-[10px] text-[#D4AF37] font-semibold tracking-wider uppercase">
                {user?.role || 'CEO'}
              </span>
            </div>
          )}
        </div>

        {(!collapsed || isMobileView) && (
          <button
            onClick={() => {
              logout();
              if (onMobileClose) onMobileClose();
            }}
            className="p-1.5 rounded-lg text-slate-400 hover:text-red-400 hover:bg-red-500/10 transition-colors cursor-pointer"
            title="Sign Out of Session"
          >
            <LogOut className="w-4 h-4" />
          </button>
        )}
      </div>
    </>
  );

  return (
    <>
      {/* Desktop Sidebar (hidden on mobile) */}
      <aside
        className={`hidden md:flex relative flex-col justify-between h-screen sticky top-0 z-40 transition-all duration-300 ease-in-out bg-[#0D192E]/90 backdrop-blur-xl border-r border-[#D4AF37]/20 ${
          collapsed ? 'w-20' : 'w-64'
        }`}
      >
        {renderNavContent(false)}
      </aside>

      {/* Mobile Slide-Over Drawer Overlay */}
      {mobileOpen && (
        <div className="md:hidden fixed inset-0 z-50 flex">
          <div
            className="fixed inset-0 bg-black/80 backdrop-blur-sm transition-opacity"
            onClick={onMobileClose}
            aria-hidden="true"
          />
          <aside className="relative flex flex-col justify-between w-72 max-w-[85vw] h-full bg-[#0D192E] border-r border-[#D4AF37]/30 shadow-2xl z-50 overflow-y-auto">
            {renderNavContent(true)}
          </aside>
        </div>
      )}
    </>
  );
};

