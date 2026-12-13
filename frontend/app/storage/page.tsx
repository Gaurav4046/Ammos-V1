'use client';

import React, { useState, useEffect } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { HardDrive, AlertTriangle, ShieldCheck, Trash2, CheckCircle2, RefreshCw, FolderTree, AlertCircle, ArrowDown } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { getBackendHost } from '../../utils/apiHost';


interface StorageMetrics {
  provider: string;
  total_bytes: number;
  used_bytes: number;
  free_bytes: number;
  usage_pct: number;
  status: 'GREEN' | 'YELLOW' | 'ORANGE' | 'RED';
  future_15gb_target_bytes: number;
  reduction_required_bytes: number;
  reduction_required_mb: number;
  projected_within_target: boolean;
  warning: boolean;
}

interface StorageClassification {
  total_tracked_bytes: number;
  total_tracked_mb: number;
  categories: Record<string, Array<{ path: string; size: number }>>;
  counts: Record<string, number>;
}

export default function StoragePage() {
  const { showToast } = useToast();
  const [metrics, setMetrics] = useState<StorageMetrics | null>(null);
  const [classification, setClassification] = useState<StorageClassification | null>(null);
  const [loading, setLoading] = useState(true);
  const [cleaningCategory, setCleaningCategory] = useState<string | null>(null);

  const fetchStorageData = async () => {
    setLoading(true);
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const headers: Record<string, string> = storedToken ? { Authorization: `Bearer ${storedToken}` } : {};
      const mRes = await fetch(`${getBackendHost()}/api/v1/storage/metrics`, { headers });

      if (mRes.ok) {
        setMetrics(await mRes.json());
      } else {
        showToast('Authorization or fetch error loading Storage Manager metrics', 'error');
      }
      if (storedToken) {
        const cRes = await fetch(`${getBackendHost()}/api/v1/storage/classification`, { headers });
        if (cRes.ok) {
          setClassification(await cRes.json());
        }
      }
    } catch (err) {
      showToast('Error connecting to Storage Manager backend', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStorageData();
  }, []);

  const handleCleanup = async (category: string) => {
    setCleaningCategory(category);
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/storage/cleanup`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(storedToken ? { Authorization: `Bearer ${storedToken}` } : {}),
        },
        body: JSON.stringify({ category })
      });

      const data = await res.json();
      if (res.ok && data.success) {
        showToast(`Reclaimed ${data.reclaimed_mb} MB from ${category} cleanup`, 'success');
        fetchStorageData();
      } else {
        showToast(data.detail || data.error || 'Cleanup failed', 'error');
      }
    } catch (err) {
      showToast('Cleanup request failed', 'error');
    } finally {
      setCleaningCategory(null);
    }
  };

  return (
    <AppLayout>
      <div className="p-8 max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <div className="flex justify-between items-center bg-gradient-to-r from-[#08111F] via-[#0F1C31] to-[#08111F] p-6 rounded-2xl border border-[#D4AF37]/30 shadow-2xl backdrop-blur-xl">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-wide flex items-center gap-3">
              <HardDrive className="w-8 h-8 text-[#D4AF37]" /> Intelligent Storage Manager & 15 GB Target Monitor
            </h1>
            <p className="text-gray-400 mt-1 text-sm">
              Provider-agnostic storage classification, retention policies, Telegram owner decision workflow, and 15 GB free plan preparation.
            </p>
          </div>
          <button
            onClick={fetchStorageData}
            disabled={loading}
            className="flex items-center gap-2 px-5 py-2.5 bg-[#D4AF37]/10 hover:bg-[#D4AF37]/20 border border-[#D4AF37]/50 text-[#D4AF37] font-semibold rounded-xl transition-all shadow-lg cursor-pointer"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh Storage
          </button>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 animate-pulse">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-40 bg-[#0F1C31]/50 rounded-xl border border-gray-800" />
            ))}
          </div>
        ) : metrics ? (
          <>
            {/* Storage Status & 15 GB Target Projection */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-[#0F1C31] p-6 rounded-xl border border-[#D4AF37]/40 shadow-xl">
                <div className="flex justify-between items-center">
                  <span className="text-xs font-bold text-gray-400 uppercase">Provider Status</span>
                  <span className={`px-3 py-1 text-xs font-bold rounded-full border ${metrics.status === 'GREEN' ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' : 'bg-amber-500/10 text-amber-400 border-amber-500/30'}`}>
                    {metrics.status}
                  </span>
                </div>
                <div className="text-3xl font-extrabold text-white mt-3">{metrics.provider}</div>
                <p className="text-xs text-gray-400 mt-1">Usage: {metrics.usage_pct}% of total storage</p>
              </div>

              <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl">
                <span className="text-xs font-bold text-gray-400 uppercase">Tracked Workspace Storage</span>
                <div className="text-3xl font-extrabold text-white mt-3">{classification?.total_tracked_mb || 0} MB</div>
                <p className="text-xs text-emerald-400 mt-1">Provider Agnostic Abstraction</p>
              </div>

              <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl">
                <span className="text-xs font-bold text-gray-400 uppercase">Future 15 GB Free Target</span>
                <div className="text-3xl font-extrabold text-white mt-3">15 GB Plan Target</div>
                <p className="text-xs text-gray-400 mt-1">
                  {metrics.projected_within_target ? 'Current usage within 15 GB target.' : `Reduction needed: ${metrics.reduction_required_mb} MB`}
                </p>
              </div>
            </div>

            {/* Retention & Classification Management */}
            <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl space-y-6">
              <h2 className="text-xl font-bold text-white flex items-center gap-2">
                <FolderTree className="w-5 h-5 text-[#D4AF37]" /> Intelligent File Classification & Retention Actions
              </h2>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {classification && Object.entries(classification.counts).map(([cat, count]) => {
                  const isProtected = ['CRITICAL', 'IMPORTANT', 'OWNER_ONLY', 'UNKNOWN'].includes(cat);
                  return (
                    <div key={cat} className="p-5 rounded-xl bg-[#08111F] border border-gray-800 flex flex-col justify-between space-y-3">
                      <div>
                        <div className="flex justify-between items-center">
                          <span className="text-xs font-bold text-gray-300 uppercase">{cat}</span>
                          <span className={`px-2 py-0.5 text-[10px] font-bold rounded ${isProtected ? 'bg-blue-500/10 text-blue-400 border border-blue-500/30' : 'bg-amber-500/10 text-amber-400 border border-amber-500/30'}`}>
                            {isProtected ? 'PROTECTED' : 'CLEANABLE'}
                          </span>
                        </div>
                        <div className="text-2xl font-extrabold text-white mt-2">{count} files</div>
                      </div>

                      {!isProtected && count > 0 && (
                        <button
                          onClick={() => handleCleanup(cat)}
                          disabled={cleaningCategory === cat}
                          className="w-full flex items-center justify-center gap-2 py-2 bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 text-xs font-semibold rounded-lg transition-all cursor-pointer"
                        >
                          <Trash2 className="w-3.5 h-3.5" /> {cleaningCategory === cat ? 'Cleaning...' : `Clean ${cat}`}
                        </button>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          </>
        ) : null}
      </div>
    </AppLayout>
  );
}
