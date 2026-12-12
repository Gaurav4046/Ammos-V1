'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { DataTable, Column } from '../../components/DataTable';
import {
  fetchKAREAssets,
  searchKARESimilarity,
  generateAutoReuseRecommendations,
  fetchCEOReuseDashboard,
} from '../../services/api';
import { Database, Search, Repeat, Clock, DollarSign, Award, Layers, Sparkles, FileText, Code } from 'lucide-react';
import { useToast } from '../../components/ToastContext';

import { PageExplainer } from '../../components/PageExplainer';

export default function KnowledgeReusePage() {
  const [loading, setLoading] = useState(true);
  const [assets, setAssets] = useState<any[]>([]);
  const [ceoDashboard, setCeoDashboard] = useState<any>(null);
  const { showToast } = useToast();

  // Search State
  const [searchTitle, setSearchTitle] = useState('FastAPI Next.js Microservice Portal');
  const [category, setCategory] = useState('PROGRAMMING');
  const [searchResult, setSearchResult] = useState<any>(null);
  const [autoReuseRec, setAutoReuseRec] = useState<any>(null);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const [assetList, ceoRes] = await Promise.all([
          fetchKAREAssets(),
          fetchCEOReuseDashboard(),
        ]);
        setAssets(assetList || []);
        setCeoDashboard(ceoRes);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handleSearchSimilarity = async (e: React.FormEvent) => {
    e.preventDefault();
    showToast('Searching KARE Asset Library...', 'Computing Similarity Score & Time Savings', 'info');
    const [simRes, recRes] = await Promise.all([
      searchKARESimilarity(searchTitle, category),
      generateAutoReuseRecommendations(searchTitle, category),
    ]);
    setSearchResult(simRes);
    setAutoReuseRec(recRes);
    showToast(
      'KARE Intelligence Search Complete',
      `Similarity Score: ${simRes?.overall_similarity_score}% (Saved ${simRes?.estimated_time_saved_hours} hrs)`,
      'success'
    );
  };

  const columns: Column<any>[] = [
    { header: 'Asset ID', accessor: 'asset_id' },
    { header: 'Asset Name', accessor: 'asset_name', sortable: true },
    { header: 'Category', accessor: (r) => <span className="badge badge-info">{r.category}</span> },
    { header: 'Domain', accessor: 'domain' },
    {
      header: 'Reuse Count',
      accessor: (r) => <span className="font-extrabold text-[#D4AF37]">{r.reuse_count}x</span>,
    },
    {
      header: 'Time Saved',
      accessor: (r) => <span className="font-bold text-slate-200">{r.time_saved_hours_total} hrs</span>,
    },
    {
      header: 'Profit Enabled',
      accessor: (r) => <span className="font-extrabold text-emerald-400">${r.profit_enabled_usd?.toLocaleString('en-US')}</span>,
    },
    {
      header: 'Quality Score',
      accessor: (r) => <span className="font-bold text-slate-200">{r.quality_score}%</span>,
    },
  ];

  return (
    <AppLayout title="Knowledge & Asset Reuse Engine (KARE) Dashboard">
      {/* Plain English 4-Question Page Explainer */}
      <PageExplainer
        title="Knowledge & Asset Reuse Engine (KARE)"
        whatIsThisPage="Your permanent asset library and similarity search engine storing code snippets, design templates, prompts, and proposals from completed work."
        whenToOpen="Whenever a new project arrives to calculate similarity scores and auto-recommend matching pre-built assets."
        whatActionsToPerform="Run similarity searches on new project titles to calculate turnaround time saved, cost reductions, and profit boosts."
        whenToLeave="Once turnkey asset recommendations (proposal, architecture, WBS, QA checklist) are attached to the project."
      />

      {/* Top Banner KPI Cards */}
      <section className="grid-cols-4">
        <KpiCard
          title="Total Reusable Assets"
          value={`${ceoDashboard?.total_reusable_assets || assets.length || 9} Assets`}
          change="30+ Asset Types"
          trend="positive"
          icon={Database}
          subtext="Zero Friction Reuse"
          loading={loading}
          tooltipExplanation="Count of code snippets, UI components, prompts, proposals, and design assets saved in your permanent library."
        />
        <KpiCard
          title="Total Hours Saved"
          value={`${ceoDashboard?.overall_hours_saved_total || 314} Hours`}
          change="Exponential Efficiency"
          trend="positive"
          icon={Clock}
          subtext="Automated WBS"
          loading={loading}
          tooltipExplanation="Cumulative human labor hours saved across all projects by reusing pre-built templates and components."
        />
        <KpiCard
          title="Total Delivery Cost Saved"
          value={`$${(ceoDashboard?.overall_cost_saved_usd_total || 10990).toLocaleString('en-US')}`}
          change="Internal Delivery ROI"
          trend="positive"
          icon={DollarSign}
          subtext="Net Profit Multiplier"
          loading={loading}
          tooltipExplanation="Total financial savings generated by reusing code and design assets instead of rebuilding them."
        />
        <KpiCard
          title="Captured Project Bundles"
          value={`${ceoDashboard?.total_project_bundles || 12} Bundles`}
          change="Knowledge Graph Linked"
          trend="positive"
          icon={Layers}
          subtext="Memory Layer Synced"
          loading={loading}
          tooltipExplanation="Complete 30+ asset bundles captured from completed projects for future intelligence retrieval."
        />
      </section>

      {/* Main Grid: CEO Reuse Insights & Similarity Search */}
      <section className="grid-cols-3">
        {/* Similarity Engine Search & Auto-Reuse Panel */}
        <div className="glass-card flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#D4AF37]/15">
              <h3 className="text-sm font-extrabold text-white flex items-center gap-2">
                <Search className="w-4 h-4 text-[#D4AF37]" /> Similarity & Auto-Reuse Engine
              </h3>
              <span className="badge badge-gold font-bold">KARE V2</span>
            </div>

            <form onSubmit={handleSearchSimilarity} className="space-y-3">
              <div>
                <label className="text-[11px] text-slate-400 font-semibold mb-1 block">New Project Title</label>
                <input
                  type="text"
                  value={searchTitle}
                  onChange={(e) => setSearchTitle(e.target.value)}
                  placeholder="e.g. Logo Design, FastAPI Portal, Power BI..."
                  required
                />
              </div>

              <div>
                <label className="text-[11px] text-slate-400 font-semibold mb-1 block">Category Domain</label>
                <select value={category} onChange={(e) => setCategory(e.target.value)}>
                  <option value="PROGRAMMING">Programming & Architecture</option>
                  <option value="DESIGN">Design & Branding</option>
                  <option value="ANALYTICS">Analytics & Dashboards</option>
                  <option value="MARKETING">Marketing & Copy</option>
                  <option value="3D_GRAPHICS">3D & Media</option>
                </select>
              </div>

              <button type="submit" className="btn btn-gold w-full text-xs py-2 font-bold mt-2">
                Run Similarity Search & Auto-Reuse Package
              </button>
            </form>

            {searchResult && (
              <div className="mt-4 p-3 rounded-xl bg-[#0F172A] border border-[#D4AF37]/30 text-xs space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-slate-400 font-medium">Similarity Match:</span>
                  <span className="font-extrabold text-[#D4AF37]">{searchResult.overall_similarity_score}%</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Reuse Potential:</span>
                  <span className="font-bold text-emerald-400">{searchResult.overall_reuse_score}%</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Estimated Time Saved:</span>
                  <span className="font-semibold text-slate-200">{searchResult.estimated_time_saved_hours} Hours</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Estimated Cost Saved:</span>
                  <span className="font-semibold text-emerald-400">${searchResult.estimated_cost_saved_usd}</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Net Profit Increase:</span>
                  <span className="font-extrabold text-emerald-400">+${searchResult.estimated_profit_increase_usd}</span>
                </div>

                {/* Top Matched Asset Items */}
                <div className="pt-2 border-t border-slate-800">
                  <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-1">
                    Top Matched Reusable Assets:
                  </span>
                  <div className="space-y-1">
                    {searchResult.top_matches?.map((m: any, idx: number) => (
                      <div key={idx} className="flex justify-between items-center text-[11px] text-slate-300">
                        <span className="truncate max-w-[170px]">{m.title}</span>
                        <span className="badge badge-info">{m.similarity_score}%</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Turnaround Reduction Banner */}
          {autoReuseRec && (
            <div className="mt-4 p-3 rounded-xl bg-slate-900 border border-slate-800 text-xs">
              <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-1">
                Auto-Reuse Turnaround Impact
              </span>
              <p className="text-slate-300 text-[11px]">{autoReuseRec.recommendation_summary}</p>
            </div>
          )}
        </div>

        {/* CEO Insights & Permanent Asset Library */}
        <div className="glass-card lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between pb-2 border-b border-[#D4AF37]/15">
            <h3 className="text-sm font-extrabold text-white flex items-center gap-2">
              <Award className="w-4 h-4 text-[#D4AF37]" /> CEO Reuse & Asset ROI Insights
            </h3>
            <span className="badge badge-gold">Never Start From Zero</span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            {/* Most Reused Assets */}
            <div className="p-3 rounded-xl bg-[#0F172A] border border-[#D4AF37]/20">
              <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-2">
                Most Reused Assets Across Projects
              </span>
              <div className="space-y-1.5">
                {ceoDashboard?.most_reused_assets?.map((item: any, idx: number) => (
                  <div key={idx} className="flex justify-between items-center text-slate-200">
                    <span className="font-semibold truncate max-w-[180px]">{item.name}</span>
                    <span className="font-extrabold text-[#D4AF37]">{item.reuse_count}x Reused</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Top Revenue Templates */}
            <div className="p-3 rounded-xl bg-[#0F172A] border border-[#D4AF37]/20">
              <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-2">
                Highest Profit Enabled Templates
              </span>
              <div className="space-y-1.5">
                {ceoDashboard?.highest_roi_assets?.map((item: any, idx: number) => (
                  <div key={idx} className="flex justify-between items-center text-slate-200">
                    <span className="font-semibold truncate max-w-[170px]">{item.name}</span>
                    <span className="font-extrabold text-emerald-400">${item.profit_enabled_usd?.toLocaleString('en-US')}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Asset Library Table */}
          <div>
            <h4 className="text-xs font-bold text-slate-300 mb-2">Permanent Reusable Asset Library</h4>
            <DataTable columns={columns} data={assets} loading={loading} />
          </div>
        </div>
      </section>
    </AppLayout>
  );
}
