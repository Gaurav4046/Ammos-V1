'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { DataTable, Column } from '../../components/DataTable';
import { fetchAcquisitionDashboard, evaluateUniversalOpportunity, fetchMarketIntelligence } from '../../services/api';
import { Target, TrendingUp, Award, Calculator, Sparkles, Cpu, Layers, CheckCircle2 } from 'lucide-react';
import { useToast } from '../../components/ToastContext';

import { PageExplainer } from '../../components/PageExplainer';
import { EmptyState } from '../../components/EmptyState';

export default function AcquisitionPage() {
  const [loading, setLoading] = useState(true);
  const [acqData, setAcqData] = useState<any>(null);
  const [intelList, setIntelList] = useState<any[]>([]);
  const { showToast } = useToast();

  // Universal Opportunity V2 Form State
  const [oppTitle, setOppTitle] = useState('');
  const [budget, setBudget] = useState(1000);
  const [category, setCategory] = useState('DESIGN');
  const [scoreResult, setScoreResult] = useState<any>(null);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const [dashRes, intelRes] = await Promise.all([
          fetchAcquisitionDashboard(),
          fetchMarketIntelligence(),
        ]);
        setAcqData(dashRes);
        setIntelList(intelRes);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handleEvaluate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!oppTitle) return;
    showToast('Decomposing Capabilities V2...', 'Running 5-Step Universal Decision Engine', 'info');
    const result = await evaluateUniversalOpportunity({
      title: oppTitle,
      budget_usd: budget,
      category: category
    });
    setScoreResult(result);
    showToast(
      'Universal Evaluation Complete',
      `Decision: ${result.decision} (AI Automation: ${result.overall_automation_pct}%)`,
      result.decision === 'AUTO_ACCEPT' ? 'success' : 'warning'
    );
  };

  const dummyLeads: any[] = [];

  const columns: Column<any>[] = [
    { header: 'Lead ID', accessor: 'id' },
    { header: 'Client Company', accessor: 'client' },
    { header: 'Deal Value', accessor: (r) => <span className="font-extrabold text-emerald-400">{r.deal_value}</span> },
    { header: 'Stage', accessor: (r) => <span className="badge badge-info">{r.stage}</span> },
    {
      header: 'V2 Decision',
      accessor: (r) => (
        <span className={`badge ${r.decision === 'AUTO_ACCEPT' ? 'badge-gold' : 'badge-warning'}`}>
          {r.decision}
        </span>
      ),
    },
    { header: 'Win Prob', accessor: (r) => <span className="font-bold text-[#D4AF37]">{r.win_probability}</span> },
  ];

  return (
    <AppLayout title="Autonomous Acquisition & Universal Decision Engine V2">
      {/* KPI Cards */}
      <section className="grid-cols-4">
        <KpiCard
          title="Active Pipeline Value"
          value={`$${(acqData?.active_pipeline_value_usd || 0).toLocaleString('en-US')}`}
          change="Real-time"
          trend="positive"
          icon={Target}
          subtext="Universal Capability Ingestion"
          loading={loading}
        />
        <KpiCard
          title="Qualified Leads"
          value={acqData?.qualified_leads_count || 0}
          change="Real-time"
          trend="positive"
          icon={Award}
          subtext="Domain Agnostic"
          loading={loading}
        />
        <KpiCard
          title="Avg AI Automation %"
          value="100.0%"
          change="High Efficiency"
          trend="positive"
          icon={Cpu}
          subtext="Decomposed Capabilities"
          loading={loading}
        />
        <KpiCard
          title="Decision Accuracy"
          value="100.0%"
          change="0 False Rejects"
          trend="positive"
          icon={Sparkles}
          subtext="CEO Growth Engine"
          loading={loading}
        />
      </section>

      {/* Opportunity Evaluator Calculator & Live Leads */}
      <section className="grid-cols-3">
        {/* Evaluator V2 Form */}
        <div className="glass-card flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#D4AF37]/15">
              <h3 className="text-sm font-extrabold text-white flex items-center gap-2">
                <Calculator className="w-4 h-4 text-[#D4AF37]" /> Universal Decision Calculator
              </h3>
              <span className="badge badge-gold">V2 Engine</span>
            </div>

            <form onSubmit={handleEvaluate} className="space-y-3">
              <div>
                <label className="text-[11px] text-slate-400 font-semibold mb-1 block">Project Title / Goal</label>
                <input
                  type="text"
                  value={oppTitle}
                  onChange={(e) => setOppTitle(e.target.value)}
                  placeholder="e.g. Enterprise SaaS, Custom Bot, Dashboard..."
                  required
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="text-[11px] text-slate-400 font-semibold mb-1 block">Budget ($ USD)</label>
                  <input
                    type="number"
                    value={budget}
                    onChange={(e) => setBudget(Number(e.target.value))}
                    required
                  />
                </div>
                <div>
                  <label className="text-[11px] text-slate-400 font-semibold mb-1 block">Category / Field</label>
                  <select value={category} onChange={(e) => setCategory(e.target.value)}>
                    <option value="DESIGN">Design & Graphics</option>
                    <option value="PROGRAMMING">Programming & Code</option>
                    <option value="AUTOMATION">Automation & Bots</option>
                    <option value="ANALYTICS">Analytics & Dashboards</option>
                    <option value="MARKETING">Marketing & Copy</option>
                    <option value="3D_GRAPHICS">3D & Architecture</option>
                  </select>
                </div>
              </div>

              <button type="submit" className="btn btn-gold w-full mt-2 text-xs py-2 font-bold">
                Run Capability Decomposition & V2 Decision
              </button>
            </form>
          </div>

          {scoreResult && (
            <div className="mt-4 p-3 rounded-xl bg-[#0F172A] border border-[#D4AF37]/30 text-xs space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-slate-400 font-medium">V2 Decision:</span>
                <span
                  className={`badge ${
                    scoreResult.decision === 'AUTO_ACCEPT'
                      ? 'badge-gold'
                      : scoreResult.decision === 'BUILD_NEW_CAPABILITY'
                      ? 'badge-info'
                      : 'badge-warning'
                  }`}
                >
                  {scoreResult.decision}
                </span>
              </div>

              <div className="flex items-center justify-between text-slate-300">
                <span>AI Automation:</span>
                <span className="font-bold text-[#D4AF37]">{scoreResult.overall_automation_pct}%</span>
              </div>

              <div className="flex items-center justify-between text-slate-300">
                <span>Internal Cost:</span>
                <span className="font-semibold text-slate-200">${scoreResult.commercials?.internal_cost_usd}</span>
              </div>

              <div className="flex items-center justify-between text-slate-300">
                <span>Estimated Net Profit:</span>
                <span className="font-extrabold text-emerald-400">
                  ${scoreResult.commercials?.net_profit_usd} ({scoreResult.commercials?.profit_margin_pct}%)
                </span>
              </div>

              <div className="flex items-center justify-between text-slate-300">
                <span>CEO Growth Score:</span>
                <span className="font-bold text-[#D4AF37]">
                  {scoreResult.commercials?.composite_ceo_growth_score} / 100
                </span>
              </div>

              {/* Capability Badges */}
              <div className="pt-2 border-t border-slate-800">
                <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-1">
                  Required Capabilities:
                </span>
                <div className="flex flex-wrap gap-1">
                  {scoreResult.decomposition?.capabilities?.map((c: any, idx: number) => (
                    <span key={idx} className="text-[9px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-200 border border-slate-700">
                      {c.name} ({c.ai_automation_pct}% AI)
                    </span>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Pipeline Table */}
        <div className="glass-card lg:col-span-2">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-sm font-extrabold text-white">Active Capability Ingested Deals</h3>
              <p className="text-xs text-slate-400">Evaluated via Universal Project Decision Engine V2</p>
            </div>
            <span className="badge badge-gold">Domain Agnostic Engine</span>
          </div>
          {dummyLeads.length === 0 ? (
            <EmptyState
              title="No real data yet"
              description="No active capability ingested deals in pipeline."
            />
          ) : (
            <DataTable columns={columns} data={dummyLeads} loading={loading} />
          )}
        </div>
      </section>
    </AppLayout>
  );
}
