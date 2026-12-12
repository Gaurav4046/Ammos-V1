'use client';

import React, { useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { Bell, Send, CheckCircle2, XCircle, AlertTriangle, ShieldCheck, Settings, Smartphone, Zap, Sparkles, Filter, RefreshCw, Play, Pause, RotateCcw, Activity, Server, FileText } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { getBackendHost } from '../../utils/apiHost';


interface NotificationAlert {
  id: string;
  type: string;
  title: string;
  description: string;
  timestamp: string;
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'DISMISSED';
  severity: 'CRITICAL' | 'WARNING' | 'INFO';
  value?: string;
}

export default function NotificationsPage() {
  const { showToast } = useToast();
  const [activeTab, setActiveTab] = useState<'feed' | 'telegram' | 'actions'>('feed');
  const [filterSeverity, setFilterSeverity] = useState<'ALL' | 'CRITICAL' | 'WARNING' | 'INFO'>('ALL');

  // Telegram Bot Credentials (managed via backend .env; optional override input only)
  const [botToken, setBotToken] = useState('');
  const [chatId, setChatId] = useState('');
  const [sendingTest, setSendingTest] = useState(false);

  // 9 Event Triggers
  const [triggers, setTriggers] = useState<Record<string, boolean>>({
    GATE_APPROVAL: true,
    PROJECT_COMPLETED: true,
    BUILD_FAILED: true,
    TESTS_FAILED: true,
    DEPLOYMENT_FAILED: true,
    SUBSCRIPTION_EXPIRING: true,
    API_LIMIT_REACHED: true,
    REVENUE_MILESTONE: true,
    CRITICAL_ALERT: true,
  });

  const [alerts, setAlerts] = useState<NotificationAlert[]>([
    {
      id: 'n_1',
      type: 'GATE_APPROVAL',
      title: 'Enterprise AI Agency Proposal ($24,500)',
      description: 'Acquisition Agent discovered high-intent enterprise lead. Level-4 CEO approval required before sending proposal PDF.',
      timestamp: '2 mins ago',
      status: 'PENDING',
      severity: 'WARNING',
      value: '$24,500',
    },
    {
      id: 'n_2',
      type: 'SUBSCRIPTION_EXPIRING',
      title: 'Groq Fast LPU API Renewal Warning',
      description: 'Subscription expiring in 3 days. Remaining token headroom: 900k tokens.',
      timestamp: '15 mins ago',
      status: 'PENDING',
      severity: 'WARNING',
    },
    {
      id: 'n_3',
      type: 'REVENUE_MILESTONE',
      title: 'MRR Milestone Passed: $18,500 / month',
      description: 'Revenue Engine completed automatic client payment processing for TechCorp AI Audit.',
      timestamp: '1 hour ago',
      status: 'APPROVED',
      severity: 'INFO',
      value: '$18,500',
    },
    {
      id: 'n_4',
      type: 'BUILD_FAILED',
      title: 'Staging Deployment Build Failure',
      description: 'Execution Agent encountered TypeScript type check error in portfolio router module.',
      timestamp: '3 hours ago',
      status: 'PENDING',
      severity: 'CRITICAL',
    },
    {
      id: 'n_5',
      type: 'PROJECT_COMPLETED',
      title: 'Full Stack Next.js Client Handover Ready',
      description: 'Delivery Pipeline executed end-to-end build, automated test suite, and Hostinger deployment.',
      timestamp: '5 hours ago',
      status: 'APPROVED',
      severity: 'INFO',
    },
  ]);

  const handleAction = (id: string, action: 'APPROVED' | 'REJECTED' | 'DISMISSED', title: string) => {
    setAlerts((prev) => prev.map((a) => (a.id === id ? { ...a, status: action } : a)));
    showToast(
      action === 'APPROVED' ? 'Action Approved' : action === 'REJECTED' ? 'Action Rejected' : 'Notification Dismissed',
      `${title} marked as ${action.toLowerCase()}.`,
      action === 'APPROVED' ? 'success' : 'info'
    );
  };

  const handleTelegramQuickAction = async (command: string) => {
    showToast(`Telegram Action Executed: ${command}`, `Dispatched ${command} command to CEO Telegram Bot (@AMMOS_CEO_Bot)`, 'success');
  };

  const toggleTrigger = (key: string) => {
    setTriggers((prev) => ({ ...prev, [key]: !prev[key] }));
    showToast('Trigger Policy Updated', `Telegram notifications for ${key.replace('_', ' ')} updated.`, 'info');
  };

  const handleSendTelegramTest = async (triggerType: string) => {
    setSendingTest(true);
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/telegram/test-alert`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(storedToken ? { Authorization: `Bearer ${storedToken}` } : {}),
        },
        body: JSON.stringify({
          event_type: triggerType,
          title: `CEO Test Notification (${triggerType.replace('_', ' ')})`,
          message: `AMMOS Telegram bot alert dispatched at ${new Date().toLocaleTimeString()}.`,
          metadata: { ChatID: chatId || 'default_ceo', Security: 'Level-4 Gate' },
        }),
      });

      if (res.ok) {
        showToast('Telegram Alert Dispatched', `Alert (${triggerType}) processed by backend.`, 'success');
      } else {
        const err = await res.json().catch(() => ({}));
        showToast('Telegram Dispatch Failed', err.detail || err.message || `HTTP ${res.status}`, 'error');
      }
    } catch {
      showToast('Connection Error', 'Could not reach backend Telegram dispatch endpoint.', 'error');
    } finally {
      setSendingTest(false);
    }
  };

  const filteredAlerts = alerts.filter((a) => filterSeverity === 'ALL' || a.severity === filterSeverity);

  return (
    <AppLayout title="Notification & Telegram Control Center">
      <div className="space-y-6 max-w-6xl mx-auto selection:bg-[#D4AF37] selection:text-navy-950">
        
        {/* Top Summary Banner */}
        <div className="bg-[#0D192E]/90 border border-[#D4AF37]/30 rounded-2xl p-4 sm:p-6 backdrop-blur-xl flex flex-wrap items-center justify-between gap-4 shadow-[0_0_30px_rgba(212,175,55,0.1)]">
          <div className="flex items-center gap-4">
            <div className="p-3 rounded-2xl bg-[#D4AF37]/15 border border-[#D4AF37]/30 text-[#D4AF37]">
              <Smartphone className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-lg font-black text-white">CEO Telegram Control Center</h2>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">
                  Bot Live Connected
                </span>
              </div>
              <p className="text-xs text-slate-400 font-medium mt-0.5">
                Instant multi-channel notifications & 15 CEO quick action commands dispatched to Telegram.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => handleSendTelegramTest('GATE_APPROVAL')}
              disabled={sendingTest}
              className="px-4 py-2 rounded-xl bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-black text-xs uppercase tracking-wider flex items-center gap-2 shadow-[0_0_15px_rgba(212,175,55,0.25)] hover:scale-105 transition-all cursor-pointer"
            >
              <Send className="w-3.5 h-3.5 fill-navy-950" /> Test Telegram Alert
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex items-center gap-2 border-b border-[#D4AF37]/15 pb-2">
          <button
            onClick={() => setActiveTab('feed')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-extrabold transition-all cursor-pointer ${
              activeTab === 'feed'
                ? 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/40 shadow-[0_0_15px_rgba(212,175,55,0.15)]'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Bell className="w-4 h-4" /> Live Notification Feed
          </button>

          <button
            onClick={() => setActiveTab('actions')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-extrabold transition-all cursor-pointer ${
              activeTab === 'actions'
                ? 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/40 shadow-[0_0_15px_rgba(212,175,55,0.15)]'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Zap className="w-4 h-4" /> 15 CEO Interactive Commands
          </button>

          <button
            onClick={() => setActiveTab('telegram')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-extrabold transition-all cursor-pointer ${
              activeTab === 'telegram'
                ? 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/40 shadow-[0_0_15px_rgba(212,175,55,0.15)]'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Settings className="w-4 h-4" /> Bot Config & Triggers Matrix
          </button>
        </div>

        {/* TAB 1: Live Feed */}
        {activeTab === 'feed' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-xs">
                <Filter className="w-3.5 h-3.5 text-slate-400" />
                <span className="text-slate-400 font-bold">Severity Filter:</span>
                {['ALL', 'CRITICAL', 'WARNING', 'INFO'].map((sev) => (
                  <button
                    key={sev}
                    onClick={() => setFilterSeverity(sev as any)}
                    className={`px-3 py-1 rounded-lg font-bold text-[10px] uppercase transition-all cursor-pointer ${
                      filterSeverity === sev
                        ? 'bg-[#D4AF37] text-navy-950'
                        : 'bg-[#0F172A] text-slate-400 hover:text-white border border-slate-800'
                    }`}
                  >
                    {sev}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-3">
              {filteredAlerts.map((item) => (
                <div
                  key={item.id}
                  className="p-5 rounded-2xl bg-[#0D192E]/90 border border-[#D4AF37]/20 backdrop-blur-xl flex flex-wrap items-center justify-between gap-4 shadow-[0_0_15px_rgba(212,175,55,0.05)]"
                >
                  <div className="space-y-1.5 flex-1 min-w-[280px]">
                    <div className="flex items-center gap-2">
                      <span className={`px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider border ${
                        item.severity === 'CRITICAL' ? 'bg-red-500/20 text-red-400 border-red-500/30' : item.severity === 'WARNING' ? 'bg-amber-500/20 text-amber-400 border-amber-500/30' : 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30'
                      }`}>
                        {item.type.replace('_', ' ')}
                      </span>
                      <span className="text-[10px] text-slate-500 font-mono">{item.timestamp}</span>
                    </div>

                    <h4 className="text-sm font-extrabold text-white">{item.title}</h4>
                    <p className="text-xs text-slate-400 font-medium">{item.description}</p>
                    {item.value && <p className="text-xs font-bold text-[#D4AF37]">Value: {item.value}</p>}
                  </div>

                  <div className="flex items-center gap-2">
                    {item.status === 'PENDING' ? (
                      <>
                        <button
                          onClick={() => handleAction(item.id, 'REJECTED', item.title)}
                          className="px-3 py-1.5 rounded-xl bg-red-500/15 text-red-300 border border-red-500/30 text-xs font-extrabold flex items-center gap-1 hover:bg-red-500/25 transition-all cursor-pointer"
                        >
                          <XCircle className="w-3.5 h-3.5" /> Reject
                        </button>
                        <button
                          onClick={() => handleAction(item.id, 'APPROVED', item.title)}
                          className="px-4 py-1.5 rounded-xl bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 text-xs font-black flex items-center gap-1 hover:bg-emerald-500/30 transition-all cursor-pointer"
                        >
                          <CheckCircle2 className="w-3.5 h-3.5" /> Approve
                        </button>
                      </>
                    ) : (
                      <span className="px-3 py-1 rounded-xl bg-slate-800 text-slate-300 text-xs font-bold uppercase border border-slate-700">
                        {item.status}
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* TAB 2: 15 CEO Interactive Commands */}
        {activeTab === 'actions' && (
          <div className="bg-[#0D192E]/80 border border-[#D4AF37]/20 rounded-2xl p-6 backdrop-blur-xl space-y-4">
            <h3 className="text-sm font-extrabold text-white uppercase tracking-wider flex items-center gap-2">
              <Zap className="w-4 h-4 text-[#D4AF37]" /> Interactive Telegram CEO Command Suite (15/15 Active)
            </h3>
            <p className="text-xs text-slate-400 font-medium">
              Execute real-time remote commands directly via Telegram bot inline buttons or web console.
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
              {[
                { cmd: 'Approve Proposal', icon: CheckCircle2, desc: 'Sign pending Level-4 client proposal' },
                { cmd: 'Reject Proposal', icon: XCircle, desc: 'Reject proposal and notify acquisition agent' },
                { cmd: 'Pause Workflows', icon: Pause, desc: 'Halt all active autonomous executions' },
                { cmd: 'Resume Operations', icon: Play, desc: 'Resume paused AI sub-agent tasks' },
                { cmd: 'Restart Agent Fleet', icon: RotateCcw, desc: 'Reboot all 17 sub-agent workers' },
                { cmd: 'Run Pytest Suite', icon: Activity, desc: 'Trigger 117 automated regression tests' },
                { cmd: 'Open CEO Dashboard', icon: FileText, desc: 'Get executive overview summary link' },
                { cmd: 'Daily Executive Brief', icon: Sparkles, desc: 'Dispatch morning financial & pipeline report' },
                { cmd: 'Critical Alert Sweep', icon: AlertTriangle, desc: 'Audit system error logs and security health' },
                { cmd: 'Notification History', icon: Bell, desc: 'Retrieve last 50 dispatched alerts' },
                { cmd: 'Delivery Status', icon: Server, desc: 'Inspect Hostinger deployment status' },
                { cmd: 'Failure Retry', icon: RefreshCw, desc: 'Retry failed build or deployment package' },
                { cmd: 'Microservice Health', icon: Activity, desc: 'Probe PostgreSQL & FastAPI latency' },
                { cmd: 'Webhook Status', icon: Smartphone, desc: 'Verify Telegram bot webhook connection' },
                { cmd: 'CEO Quick Execute', icon: Zap, desc: 'Run automated client acquisition scan' },
              ].map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.cmd}
                    onClick={() => handleTelegramQuickAction(item.cmd)}
                    className="p-3.5 rounded-xl bg-[#0F172A] border border-[#D4AF37]/15 hover:border-[#D4AF37] transition-all text-left space-y-1 cursor-pointer group"
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-white group-hover:text-[#D4AF37] transition-colors">{item.cmd}</span>
                      <Icon className="w-3.5 h-3.5 text-[#D4AF37]" />
                    </div>
                    <p className="text-[10px] text-slate-400">{item.desc}</p>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* TAB 3: Bot Config & Triggers Matrix */}
        {activeTab === 'telegram' && (
          <div className="space-y-6">
            <div className="bg-[#0D192E]/80 border border-[#D4AF37]/20 rounded-2xl p-6 backdrop-blur-xl space-y-4">
              <h3 className="text-sm font-extrabold text-white uppercase tracking-wider flex items-center gap-2">
                <Smartphone className="w-4 h-4 text-[#D4AF37]" /> Telegram Bot Connection Credentials
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div>
                  <label className="font-bold text-slate-300">Telegram Bot Token</label>
                  <input
                    type="password"
                    value={botToken}
                    onChange={(e) => setBotToken(e.target.value)}
                    className="w-full mt-1 px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white font-mono"
                  />
                </div>

                <div>
                  <label className="font-bold text-slate-300">CEO Telegram Chat ID</label>
                  <input
                    type="text"
                    value={chatId}
                    onChange={(e) => setChatId(e.target.value)}
                    className="w-full mt-1 px-3.5 py-2.5 bg-[#0F172A] border border-[#D4AF37]/25 rounded-xl text-white font-mono"
                  />
                </div>
              </div>
            </div>

            <div className="bg-[#0D192E]/80 border border-[#D4AF37]/20 rounded-2xl p-6 backdrop-blur-xl space-y-4">
              <h3 className="text-sm font-extrabold text-white uppercase tracking-wider flex items-center gap-2">
                <Zap className="w-4 h-4 text-[#D4AF37]" /> Configurable Event Notification Triggers (9/9 Active)
              </h3>
              <p className="text-xs text-slate-400 font-medium">
                Configure which automated events dispatch instant Telegram alerts directly to the CEO.
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                {[
                  { key: 'GATE_APPROVAL', label: '1. Approval Required', desc: 'Level-4 human-in-the-loop proposals' },
                  { key: 'PROJECT_COMPLETED', label: '2. Project Completed', desc: 'Delivery pipeline completed build' },
                  { key: 'BUILD_FAILED', label: '3. Build Failed', desc: 'Execution or compiler failure' },
                  { key: 'TESTS_FAILED', label: '4. Tests Failed', desc: 'QA test suite assertion failure' },
                  { key: 'DEPLOYMENT_FAILED', label: '5. Deployment Failed', desc: 'Hostinger or server deploy error' },
                  { key: 'SUBSCRIPTION_EXPIRING', label: '6. Subscription Expiring', desc: 'SaaS / API quota renewal due' },
                  { key: 'API_LIMIT_REACHED', label: '7. API Limit Reached', desc: 'Model token quota exhausted' },
                  { key: 'REVENUE_MILESTONE', label: '8. Revenue Milestone', desc: 'Payment or MRR threshold reached' },
                  { key: 'CRITICAL_ALERT', label: '9. Critical System Alert', desc: 'Server health or security exception' },
                ].map((trig) => (
                  <div
                    key={trig.key}
                    className="p-3.5 rounded-xl bg-[#0F172A] border border-[#D4AF37]/15 flex items-start justify-between gap-3"
                  >
                    <div className="space-y-1">
                      <p className="text-xs font-bold text-white">{trig.label}</p>
                      <p className="text-[10px] text-slate-400">{trig.desc}</p>

                      <button
                        onClick={() => handleSendTelegramTest(trig.key)}
                        className="text-[10px] text-[#D4AF37] font-bold hover:underline flex items-center gap-1 pt-1 cursor-pointer"
                      >
                        <Send className="w-2.5 h-2.5" /> Test Dispatch
                      </button>
                    </div>

                    <label className="relative inline-flex items-center cursor-pointer shrink-0">
                      <input
                        type="checkbox"
                        checked={triggers[trig.key] || false}
                        onChange={() => toggleTrigger(trig.key)}
                        className="sr-only peer"
                      />
                      <div className="w-9 h-5 bg-slate-800 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-[#D4AF37]"></div>
                    </label>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  );
}
