'use client';

import React, { useState, useEffect } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { ShieldCheck, HardDrive, AlertTriangle, FileCode, CheckCircle2, RefreshCw, FileText, Layers, Activity } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { getBackendHost } from '../../utils/apiHost';


interface ComponentIntegrity {
  component: string;
  files_count: number;
  status: string;
}

interface RepoHealthData {
  status: string;
  repository_health_pct: number;
  git_branch: string;
  commit_hash: string;
  uncommitted_changes: number;
  migration_health: string;
  workspace_root: string;
  component_integrity: ComponentIntegrity[];
  [key: string]: any;
}



export default function RepositoryHealthPage() {
  const { showToast } = useToast();
  const [healthData, setHealthData] = useState<RepoHealthData | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchRepoHealth = async () => {
    setLoading(true);
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/repository/health`, {
        headers: storedToken ? { Authorization: `Bearer ${storedToken}` } : {},
      });
      if (res.ok) {
        const data = await res.json();
        setHealthData(data);
      } else {
        showToast('Failed to fetch Repository Health metrics (check auth/RBAC)', 'error');
      }
    } catch (err) {
      showToast('Error connecting to Repository Health service', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRepoHealth();
  }, []);

  return (
    <AppLayout>
      <div className="p-8 max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <div className="flex justify-between items-center bg-gradient-to-r from-[#08111F] via-[#0F1C31] to-[#08111F] p-6 rounded-2xl border border-[#D4AF37]/30 shadow-2xl backdrop-blur-xl">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-wide flex items-center gap-3">
              <ShieldCheck className="w-8 h-8 text-[#D4AF37]" /> Repository Health & Intelligence
            </h1>
            <p className="text-gray-400 mt-1 text-sm">
              Real-time SHA-256 duplicate analysis, report version authority, and automated dependency audit.
            </p>
          </div>
          <button
            onClick={fetchRepoHealth}
            disabled={loading}
            className="flex items-center gap-2 px-5 py-2.5 bg-[#D4AF37]/10 hover:bg-[#D4AF37]/20 border border-[#D4AF37]/50 text-[#D4AF37] font-semibold rounded-xl transition-all shadow-lg hover:shadow-[#D4AF37]/20 cursor-pointer"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh Metrics
          </button>
        </div>

        {/* Score & Core Cards */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 animate-pulse">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="h-32 bg-[#0F1C31]/50 rounded-xl border border-gray-800" />
            ))}
          </div>
        ) : healthData ? (
          <>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              {/* Repository Health % */}
              <div className="bg-[#0F1C31] p-6 rounded-xl border border-[#D4AF37]/40 shadow-xl relative overflow-hidden">
                <div className="flex justify-between items-start">
                  <div>
                    <span className="text-xs font-bold uppercase tracking-wider text-gray-400">Repository Health</span>
                    <div className="text-4xl font-extrabold text-white mt-2">{healthData.repository_health_pct}%</div>
                  </div>
                  <span className={`px-3 py-1 text-xs font-bold rounded-full border ${healthData.status === 'EXCELLENT' ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' : 'bg-amber-500/10 text-amber-400 border-amber-500/30'}`}>
                    {healthData.status}
                  </span>
                </div>
                <div className="w-full bg-gray-800 h-2 rounded-full mt-4 overflow-hidden">
                  <div className="bg-gradient-to-r from-amber-500 to-[#D4AF37] h-full transition-all duration-1000" style={{ width: `${healthData.repository_health_pct}%` }} />
                </div>
              </div>

              {/* Total Files & Size */}
              <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl">
                <div className="flex justify-between items-start">
                  <div>
                    <span className="text-xs font-bold uppercase tracking-wider text-gray-400">Workspace Scale</span>
                    <div className="text-2xl font-bold text-white mt-2">{healthData.total_files} Files</div>
                    <p className="text-xs text-gray-400 mt-1">{healthData.total_mb} MB tracked code</p>
                  </div>
                  <FileCode className="w-6 h-6 text-blue-400" />
                </div>
              </div>

              {/* Duplicates Found */}
              <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl">
                <div className="flex justify-between items-start">
                  <div>
                    <span className="text-xs font-bold uppercase tracking-wider text-gray-400">Exact Duplicates</span>
                    <div className="text-2xl font-bold text-white mt-2">{healthData.duplicates_count} Files</div>
                    <p className="text-xs text-emerald-400 mt-1">SHA-256 Hash Audited</p>
                  </div>
                  <AlertTriangle className="w-6 h-6 text-amber-400" />
                </div>
              </div>

              {/* Test & Security Status */}
              <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl">
                <div className="flex justify-between items-start">
                  <div>
                    <span className="text-xs font-bold uppercase tracking-wider text-gray-400">System Posture</span>
                    <div className="text-lg font-bold text-emerald-400 mt-2">{healthData.test_status}</div>
                    <p className="text-xs text-gray-400 mt-1">Security: {healthData.security_status}</p>
                  </div>
                  <CheckCircle2 className="w-6 h-6 text-emerald-400" />
                </div>
              </div>
            </div>

            {/* Report Version Intelligence */}
            <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl space-y-4">
              <h2 className="text-xl font-bold text-white flex items-center gap-2">
                <FileText className="w-5 h-5 text-[#D4AF37]" /> Report Version Family Intelligence
              </h2>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-gray-300">
                  <thead className="bg-[#08111F] text-xs uppercase text-gray-400 border-b border-gray-800">
                    <tr>
                      <th className="p-3">Report Family</th>
                      <th className="p-3">Authoritative Report</th>
                      <th className="p-3">Superseded Candidates</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-800">
                    {Object.entries(healthData.report_families).map(([family, details]: [string, any]) => (
                      <tr key={family} className="hover:bg-gray-800/30">
                        <td className="p-3 font-semibold text-white">{family}</td>
                        <td className="p-3 text-emerald-400 font-medium">{details?.authoritative || 'None'}</td>
                        <td className="p-3 text-gray-400">
                          {details?.superseded && details.superseded.length > 0 ? details.superseded.join(', ') : 'None (Latest)'}
                        </td>
                      </tr>
                    ))}

                  </tbody>
                </table>
              </div>
            </div>

            {/* Code Classification Breakdown */}
            <div className="bg-[#0F1C31] p-6 rounded-xl border border-gray-800 shadow-xl space-y-4">
              <h2 className="text-xl font-bold text-white flex items-center gap-2">
                <Layers className="w-5 h-5 text-[#D4AF37]" /> Codebase Classification Breakdown
              </h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {Object.entries(healthData.classifications).map(([category, count]: [string, any]) => (
                  <div key={category} className="p-4 rounded-lg bg-[#08111F] border border-gray-800">
                    <span className="text-xs text-gray-400 uppercase font-bold">{category}</span>
                    <div className="text-2xl font-bold text-white mt-1">{String(count)} files</div>
                  </div>
                ))}

              </div>
            </div>
          </>
        ) : (
          <div className="text-center py-12 text-gray-400">No repository health data available.</div>
        )}
      </div>
    </AppLayout>
  );
}
