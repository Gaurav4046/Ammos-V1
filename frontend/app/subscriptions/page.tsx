'use client';

import React, { useState, useEffect } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { CreditCard, DollarSign, Calendar, AlertTriangle, ShieldCheck, Plus, RefreshCw, Cpu, Activity, Zap, CheckCircle2, ExternalLink, Globe, Database, Server, Mail, Layers, GitBranch, MessageSquare, Filter, X } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { getBackendHost } from '../../utils/apiHost';


interface SubscriptionItem {
  id: string;
  name: string;
  provider: string;
  logo: string;
  category: string;
  status: 'ACTIVE' | 'WARNING' | 'EXPIRED' | 'CRITICAL';
  health: 'HEALTHY' | 'WARNING' | 'CRITICAL';
  plan: string;
  country: string;
  billing_cycle: string;
  renewal_date: string;
  expiry_date: string;
  remaining_days: number;
  auto_renew: boolean;
  monthly_cost: number;
  currency: string;
  monthly_usage: string;
  daily_usage: string;
  api_quota: string;
  remaining_requests: string;
  remaining_tokens: string;
  health_indicator: 'GREEN' | 'AMBER' | 'RED';
  doc_link: string;
  official_website: string;
  notes: string;
  alert_threshold: string;
}

export default function SubscriptionsPage() {
  const { showToast } = useToast();
  const [subscriptions, setSubscriptions] = useState<SubscriptionItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeCategory, setActiveCategory] = useState<string>('ALL');
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [selectedSubDetail, setSelectedSubDetail] = useState<SubscriptionItem | null>(null);

  // Form State
  const [newName, setNewName] = useState('');
  const [newProvider, setNewProvider] = useState('');
  const [newCategory, setNewCategory] = useState('AI LLM Engine');
  const [newPlan, setNewPlan] = useState('Pro Plan');
  const [newCost, setNewCost] = useState('49');

  useEffect(() => {
    fetchSubscriptions();
  }, []);

  const fetchSubscriptions = async () => {
    setLoading(true);
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/subscriptions`, {
        headers: storedToken ? { Authorization: `Bearer ${storedToken}` } : {},
      });
      if (res.ok) {
        const data = await res.json();
        setSubscriptions(data.subscriptions || []);
      } else {
        setSubscriptions([]);
        showToast('Error', 'Unable to fetch subscriptions from backend.', 'error');
      }
    } catch {
      setSubscriptions([]);
      showToast('Connection Error', 'Subscriptions endpoint unreachable.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const useFallbackData = () => {
    setSubscriptions([
      {
        id: 'sub_gemini',
        name: 'Gemini Pro 1.5 & Flash',
        provider: 'Google DeepMind',
        logo: 'Sparkles',
        category: 'AI LLM Engine',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Tier 3 Pay-As-You-Go',
        country: 'United States',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-29',
        expiry_date: '2026-08-29',
        remaining_days: 22,
        auto_renew: true,
        monthly_cost: 150.00,
        currency: 'USD',
        monthly_usage: '3.42M tokens',
        daily_usage: '124k tokens',
        api_quota: '10M tokens / mo',
        remaining_requests: '876,000 reqs',
        remaining_tokens: '6.58M tokens',
        health_indicator: 'GREEN',
        doc_link: 'https://ai.google.dev/docs',
        official_website: 'https://deepmind.google/technologies/gemini/',
        notes: 'Primary reasoning engine for research and decision capabilities.',
        alert_threshold: '85% Quota Used',
      },
      {
        id: 'sub_openrouter',
        name: 'OpenRouter Multi-LLM Gateway',
        provider: 'OpenRouter Inc.',
        logo: 'Cpu',
        category: 'AI Model Router',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Pro API Credits',
        country: 'United States',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-21',
        expiry_date: '2026-08-21',
        remaining_days: 14,
        auto_renew: true,
        monthly_cost: 100.00,
        currency: 'USD',
        monthly_usage: '2.10M tokens',
        daily_usage: '85k tokens',
        api_quota: '5M tokens / mo',
        remaining_requests: '410,000 reqs',
        remaining_tokens: '2.90M tokens',
        health_indicator: 'GREEN',
        doc_link: 'https://openrouter.ai/docs',
        official_website: 'https://openrouter.ai/',
        notes: 'Unified fallback router for DeepSeek, Claude, and LLaMA models.',
        alert_threshold: '80% Quota Used',
      },
      {
        id: 'sub_groq',
        name: 'Groq Fast LPU Inference',
        provider: 'Groq Inc.',
        logo: 'Zap',
        category: 'High-Speed Inference',
        status: 'WARNING',
        health: 'WARNING',
        plan: 'Developer Scale',
        country: 'United States',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-10',
        expiry_date: '2026-08-10',
        remaining_days: 3,
        auto_renew: true,
        monthly_cost: 80.00,
        currency: 'USD',
        monthly_usage: '7.10M tokens',
        daily_usage: '380k tokens',
        api_quota: '8M tokens / mo',
        remaining_requests: '45,000 reqs',
        remaining_tokens: '900k tokens',
        health_indicator: 'AMBER',
        doc_link: 'https://console.groq.com/docs',
        official_website: 'https://groq.com/',
        notes: 'Ultra-low latency LPU engine for real-time sub-agent execution.',
        alert_threshold: '90% Quota Used',
      },
      {
        id: 'sub_github',
        name: 'GitHub Enterprise & Actions',
        provider: 'GitHub / Microsoft',
        logo: 'GitBranch',
        category: 'DevOps & CI/CD',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Enterprise Team (5 Seats)',
        country: 'United States',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-25',
        expiry_date: '2026-08-25',
        remaining_days: 18,
        auto_renew: true,
        monthly_cost: 105.00,
        currency: 'USD',
        monthly_usage: '14,200 Build Mins',
        daily_usage: '480 Mins',
        api_quota: '50,000 Mins / mo',
        remaining_requests: '35,800 Mins',
        remaining_tokens: 'N/A',
        health_indicator: 'GREEN',
        doc_link: 'https://docs.github.com/',
        official_website: 'https://github.com/',
        notes: 'Source control management, automated testing, and CI/CD pipelines.',
        alert_threshold: '85% Build Time Used',
      },
      {
        id: 'sub_telegram',
        name: 'Telegram Bot Command API',
        provider: 'Telegram Messenger Inc.',
        logo: 'MessageSquare',
        category: 'Notifications & Alerts',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Free Bot API Unlimited',
        country: 'UAE',
        billing_cycle: 'Perpetual',
        renewal_date: 'Perpetual',
        expiry_date: 'Perpetual',
        remaining_days: 999,
        auto_renew: true,
        monthly_cost: 0.00,
        currency: 'USD',
        monthly_usage: '14,200 Webhooks',
        daily_usage: '820 Webhooks',
        api_quota: 'Unlimited',
        remaining_requests: 'Unlimited',
        remaining_tokens: 'N/A',
        health_indicator: 'GREEN',
        doc_link: 'https://core.telegram.org/bots/api',
        official_website: 'https://telegram.org/',
        notes: 'CEO alert dispatcher and inline action command center.',
        alert_threshold: 'None',
      },
      {
        id: 'sub_hostinger',
        name: 'Hostinger Cloud VPS Hosting',
        provider: 'Hostinger',
        logo: 'Server',
        category: 'Hosting & Infrastructure',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Cloud Startup (4 vCPU / 16GB)',
        country: 'Lithuania',
        billing_cycle: 'Monthly',
        renewal_date: '2026-09-04',
        expiry_date: '2026-09-04',
        remaining_days: 28,
        auto_renew: true,
        monthly_cost: 49.00,
        currency: 'USD',
        monthly_usage: '1.2 TB Bandwidth',
        daily_usage: '40 GB Bandwidth',
        api_quota: '10 TB Bandwidth / mo',
        remaining_requests: '8.8 TB',
        remaining_tokens: 'N/A',
        health_indicator: 'GREEN',
        doc_link: 'https://support.hostinger.com/',
        official_website: 'https://www.hostinger.com/',
        notes: 'Production VPS server hosting FastAPI backend and PostgreSQL DB.',
        alert_threshold: '80% Disk Capacity Used',
      },
      {
        id: 'sub_cloudflare',
        name: 'Cloudflare Pro & Zero Trust',
        provider: 'Cloudflare',
        logo: 'ShieldCheck',
        category: 'DNS & CDN',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Pro Tier + Access Guard',
        country: 'United States',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-19',
        expiry_date: '2026-08-19',
        remaining_days: 12,
        auto_renew: true,
        monthly_cost: 25.00,
        currency: 'USD',
        monthly_usage: '480k Requests',
        daily_usage: '16k Requests',
        api_quota: 'Unlimited DNS / WAF',
        remaining_requests: 'Unlimited',
        remaining_tokens: 'N/A',
        health_indicator: 'GREEN',
        doc_link: 'https://developers.cloudflare.com/',
        official_website: 'https://www.cloudflare.com/',
        notes: 'SSL certificates, edge proxying, WAF rules, and DDoS protection.',
        alert_threshold: 'None',
      },
      {
        id: 'sub_vercel',
        name: 'Vercel Pro Platform',
        provider: 'Vercel Inc.',
        logo: 'Globe',
        category: 'Frontend Hosting',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Pro Team Seat',
        country: 'United States',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-27',
        expiry_date: '2026-08-27',
        remaining_days: 20,
        auto_renew: true,
        monthly_cost: 20.00,
        currency: 'USD',
        monthly_usage: '180 GB Bandwidth',
        daily_usage: '6 GB Bandwidth',
        api_quota: '1 TB Bandwidth / mo',
        remaining_requests: '820 GB',
        remaining_tokens: 'N/A',
        health_indicator: 'GREEN',
        doc_link: 'https://vercel.com/docs',
        official_website: 'https://vercel.com/',
        notes: 'Next.js frontend application deployment & edge function routing.',
        alert_threshold: '80% Bandwidth Used',
      },
      {
        id: 'sub_supabase',
        name: 'Supabase Postgres & Auth',
        provider: 'Supabase Inc.',
        logo: 'Database',
        category: 'Database & Realtime',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Pro Tier DB',
        country: 'Singapore',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-31',
        expiry_date: '2026-08-31',
        remaining_days: 24,
        auto_renew: true,
        monthly_cost: 25.00,
        currency: 'USD',
        monthly_usage: '2.4 GB Storage',
        daily_usage: '80 MB Writes',
        api_quota: '100 GB Storage',
        remaining_requests: '97.6 GB',
        remaining_tokens: 'N/A',
        health_indicator: 'GREEN',
        doc_link: 'https://supabase.com/docs',
        official_website: 'https://supabase.com/',
        notes: 'Realtime PostgreSQL database for user auth and telemetry logs.',
        alert_threshold: '80% DB Capacity',
      },
      {
        id: 'sub_pinecone',
        name: 'Pinecone Vector Database',
        provider: 'Pinecone Systems',
        logo: 'Layers',
        category: 'Vector DB',
        status: 'ACTIVE',
        health: 'HEALTHY',
        plan: 'Standard Pod',
        country: 'United States',
        billing_cycle: 'Monthly',
        renewal_date: '2026-08-18',
        expiry_date: '2026-08-18',
        remaining_days: 11,
        auto_renew: true,
        monthly_cost: 70.00,
        currency: 'USD',
        monthly_usage: '450k Vector Embeddings',
        daily_usage: '15k Vector Queries',
        api_quota: '1M Vectors',
        remaining_requests: '550,000 vectors',
        remaining_tokens: 'N/A',
        health_indicator: 'GREEN',
        doc_link: 'https://docs.pinecone.io/',
        official_website: 'https://www.pinecone.io/',
        notes: 'Vector similarity search for KARE Knowledge Library.',
        alert_threshold: '90% Vector Quota Used',
      },
    ]);
  };

  const handleAddSubscription = async (e: React.FormEvent) => {
    e.preventDefault();
    const newSub: SubscriptionItem = {
      id: `sub_${Date.now()}`,
      name: newName,
      provider: newProvider || 'Custom Provider',
      logo: 'Globe',
      category: newCategory,
      status: 'ACTIVE',
      health: 'HEALTHY',
      plan: newPlan,
      country: 'United States',
      billing_cycle: 'Monthly',
      renewal_date: '2026-09-06',
      expiry_date: '2026-09-06',
      remaining_days: 30,
      auto_renew: true,
      monthly_cost: parseFloat(newCost) || 0,
      currency: 'USD',
      monthly_usage: '0 Used',
      daily_usage: '0 Used',
      api_quota: 'Custom Quota',
      remaining_requests: 'Unlimited',
      remaining_tokens: 'N/A',
      health_indicator: 'GREEN',
      doc_link: 'https://google.com',
      official_website: 'https://google.com',
      notes: 'User added custom subscription.',
      alert_threshold: '85% Usage',
    };

    setSubscriptions((prev) => [newSub, ...prev]);
    setIsAddModalOpen(false);
    showToast('Subscription Added', `${newName} has been added to SaaS Fleet.`, 'success');
  };

  const totalSpend = subscriptions.reduce((acc, s) => acc + s.monthly_cost, 0);
  const warningCount = subscriptions.filter((s) => s.status === 'WARNING' || s.remaining_days <= 5).length;

  const filtered = subscriptions.filter(
    (s) => activeCategory === 'ALL' || s.category.toLowerCase().includes(activeCategory.toLowerCase())
  );

  return (
    <AppLayout title="Enterprise SaaS Subscription & API Fleet Manager">
      <div className="space-y-6 max-w-7xl mx-auto selection:bg-[#D4AF37] selection:text-navy-950">
        
        {/* Header Action Bar */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-black text-white tracking-tight flex items-center gap-2">
              <CreditCard className="w-5 h-5 text-[#D4AF37]" />
              Enterprise SaaS & API Provider Intelligence (14+ Preconfigured)
            </h2>
            <p className="text-xs text-slate-400 font-medium">
              Monitor active SaaS monthly spend, API token quotas, renewal deadlines, and documentation links.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={fetchSubscriptions}
              className="p-2 rounded-xl bg-[#0F172A] border border-[#D4AF37]/30 text-[#D4AF37] hover:bg-[#D4AF37]/15 transition-all cursor-pointer"
              title="Refresh Quotas"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
            <button
              onClick={() => setIsAddModalOpen(true)}
              className="px-4 py-2 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-extrabold text-xs uppercase tracking-wider flex items-center gap-1.5 shadow-[0_0_15px_rgba(212,175,55,0.25)] hover:scale-105 transition-all cursor-pointer"
            >
              <Plus className="w-4 h-4 stroke-[3]" /> Add SaaS / Custom Provider
            </button>
          </div>
        </div>

        {/* Top Metric Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-4 rounded-2xl bg-[#0D192E]/90 border border-[#D4AF37]/30 shadow-[0_0_20px_rgba(212,175,55,0.08)] flex items-center gap-4">
            <div className="p-3 rounded-xl bg-[#D4AF37]/15 text-[#D4AF37]">
              <DollarSign className="w-6 h-6" />
            </div>
            <div>
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Total SaaS Monthly Spend</p>
              <h3 className="text-xl font-black text-white mt-0.5">${totalSpend.toFixed(2)} / mo</h3>
              <p className="text-[10px] text-emerald-400 font-semibold">{subscriptions.length} Connected Services</p>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-[#0D192E]/90 border border-[#D4AF37]/30 shadow-[0_0_20px_rgba(212,175,55,0.08)] flex items-center gap-4">
            <div className="p-3 rounded-xl bg-emerald-500/15 text-emerald-400">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <div>
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Service Status</p>
              <h3 className="text-xl font-black text-white mt-0.5">{subscriptions.length - warningCount} Healthy</h3>
              <p className="text-[10px] text-emerald-400 font-semibold">100% Operational Uptime</p>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-[#0D192E]/90 border border-[#D4AF37]/30 shadow-[0_0_20px_rgba(212,175,55,0.08)] flex items-center gap-4">
            <div className="p-3 rounded-xl bg-amber-500/15 text-amber-400">
              <AlertTriangle className="w-6 h-6" />
            </div>
            <div>
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Renewal Warnings</p>
              <h3 className="text-xl font-black text-white mt-0.5">{warningCount} Warning</h3>
              <p className="text-[10px] text-amber-400 font-semibold">Groq due in 3 days</p>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-[#0D192E]/90 border border-[#D4AF37]/30 shadow-[0_0_20px_rgba(212,175,55,0.08)] flex items-center gap-4">
            <div className="p-3 rounded-xl bg-cyan-500/15 text-cyan-400">
              <Activity className="w-6 h-6" />
            </div>
            <div>
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Token Headroom</p>
              <h3 className="text-xl font-black text-white mt-0.5">10.3M Tokens</h3>
              <p className="text-[10px] text-cyan-400 font-semibold">LLM Fleet Capacity Available</p>
            </div>
          </div>
        </div>

        {/* Category Filters */}
        <div className="flex items-center gap-2 overflow-x-auto pb-2 border-b border-[#D4AF37]/15">
          {['ALL', 'AI', 'Hosting', 'Database', 'Notifications', 'DevOps'].map((cat) => (
            <button
              key={cat}
              onClick={() => setActiveCategory(cat)}
              className={`px-4 py-2 rounded-xl text-xs font-extrabold transition-all cursor-pointer ${
                activeCategory === cat
                  ? 'bg-[#D4AF37] text-navy-950 font-black'
                  : 'bg-[#0F172A] text-slate-400 hover:text-white border border-slate-800'
              }`}
            >
              {cat === 'ALL' ? 'All SaaS Fleet' : cat}
            </button>
          ))}
        </div>

        {/* Subscriptions Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((sub) => {
            const isWarning = sub.status === 'WARNING' || sub.remaining_days <= 5;

            return (
              <div
                key={sub.id}
                className={`p-5 rounded-2xl bg-[#0D192E]/90 border backdrop-blur-xl transition-all hover:border-[#D4AF37] space-y-4 ${
                  isWarning ? 'border-amber-500/40 shadow-[0_0_20px_rgba(245,158,11,0.1)]' : 'border-[#D4AF37]/20 shadow-[0_0_15px_rgba(212,175,55,0.05)]'
                }`}
              >
                {/* Provider Header */}
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="text-sm font-black text-white leading-snug">{sub.name}</h3>
                    <p className="text-[10px] text-[#D4AF37] font-semibold tracking-wider uppercase mt-0.5">{sub.provider}</p>
                  </div>
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider border ${
                      isWarning
                        ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
                        : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
                    }`}
                  >
                    {isWarning ? 'Renewal Warning' : 'Active'}
                  </span>
                </div>

                {/* Plan & Pricing Info */}
                <div className="grid grid-cols-2 gap-2 bg-[#0F172A] p-2.5 rounded-xl border border-slate-800 text-xs">
                  <div>
                    <p className="text-[9px] text-slate-400 font-bold uppercase">Plan Tier</p>
                    <p className="font-semibold text-white truncate">{sub.plan}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-[9px] text-slate-400 font-bold uppercase">Monthly Cost</p>
                    <p className="font-extrabold text-[#D4AF37]">${sub.monthly_cost.toFixed(2)} {sub.currency}</p>
                  </div>
                </div>

                {/* Metadata Details */}
                <div className="space-y-1.5 text-xs text-slate-300">
                  <div className="flex justify-between">
                    <span className="text-slate-400 text-[11px]">Monthly Usage:</span>
                    <span className="font-mono font-bold text-white text-[11px]">{sub.monthly_usage}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400 text-[11px]">Daily Usage:</span>
                    <span className="font-mono text-slate-300 text-[11px]">{sub.daily_usage}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400 text-[11px]">Remaining Headroom:</span>
                    <span className="font-mono text-emerald-400 font-bold text-[11px]">{sub.remaining_tokens !== 'N/A' ? sub.remaining_tokens : sub.remaining_requests}</span>
                  </div>
                  <div className="flex justify-between pt-1 border-t border-slate-800">
                    <span className="text-slate-400 text-[11px]">Renewal Date:</span>
                    <span className={`font-mono font-bold text-[11px] ${sub.remaining_days <= 5 ? 'text-amber-400' : 'text-white'}`}>
                      {sub.renewal_date} ({sub.remaining_days}d left)
                    </span>
                  </div>
                </div>

                {/* Footer Links */}
                <div className="pt-2 border-t border-slate-800/80 flex items-center justify-between text-[11px]">
                  <a
                    href={sub.doc_link}
                    target="_blank"
                    rel="noreferrer"
                    className="text-slate-400 hover:text-[#D4AF37] flex items-center gap-1 font-semibold"
                  >
                    API Docs <ExternalLink className="w-3 h-3" />
                  </a>
                  <a
                    href={sub.official_website}
                    target="_blank"
                    rel="noreferrer"
                    className="text-slate-400 hover:text-[#D4AF37] flex items-center gap-1 font-semibold"
                  >
                    Portal <Globe className="w-3 h-3" />
                  </a>
                </div>
              </div>
            );
          })}
        </div>

        {/* Add Custom SaaS Modal */}
        {isAddModalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-navy-950/80 backdrop-blur-md p-4 selection:bg-[#D4AF37] selection:text-navy-950">
            <div className="w-full max-w-md bg-[#0D192E] border border-[#D4AF37]/40 rounded-2xl p-6 shadow-[0_0_50px_rgba(212,175,55,0.2)] relative space-y-4">
              <button
                onClick={() => setIsAddModalOpen(false)}
                className="absolute top-4 right-4 text-slate-400 hover:text-white p-1 rounded-lg hover:bg-slate-800"
              >
                <X className="w-4 h-4" />
              </button>

              <h3 className="text-base font-extrabold text-white flex items-center gap-2 border-b border-[#D4AF37]/20 pb-3">
                <Plus className="w-5 h-5 text-[#D4AF37]" /> Add Unlimited Custom SaaS Provider
              </h3>

              <form onSubmit={handleAddSubscription} className="space-y-3 text-xs">
                <div>
                  <label className="font-bold text-slate-300">Service Name</label>
                  <input
                    type="text"
                    required
                    value={newName}
                    onChange={(e) => setNewName(e.target.value)}
                    placeholder="e.g. Anthropic Claude API"
                    className="w-full mt-1 px-3 py-2 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white font-medium"
                  />
                </div>

                <div>
                  <label className="font-bold text-slate-300">Provider Name</label>
                  <input
                    type="text"
                    required
                    value={newProvider}
                    onChange={(e) => setNewProvider(e.target.value)}
                    placeholder="e.g. Anthropic Inc."
                    className="w-full mt-1 px-3 py-2 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white font-medium"
                  />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="font-bold text-slate-300">Category</label>
                    <select
                      value={newCategory}
                      onChange={(e) => setNewCategory(e.target.value)}
                      className="w-full mt-1 px-3 py-2 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white"
                    >
                      <option value="AI LLM Engine">AI LLM Engine</option>
                      <option value="Hosting & Cloud">Hosting & Cloud</option>
                      <option value="Database">Database</option>
                      <option value="Notifications">Notifications</option>
                    </select>
                  </div>

                  <div>
                    <label className="font-bold text-slate-300">Monthly Cost ($)</label>
                    <input
                      type="number"
                      required
                      value={newCost}
                      onChange={(e) => setNewCost(e.target.value)}
                      className="w-full mt-1 px-3 py-2 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white font-mono"
                    />
                  </div>
                </div>

                <div className="pt-2 flex justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => setIsAddModalOpen(false)}
                    className="px-4 py-2 rounded-xl bg-[#0F172A] border border-slate-700 text-slate-300 font-bold"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-5 py-2 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-extrabold uppercase"
                  >
                    Save Subscription
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  );
}
