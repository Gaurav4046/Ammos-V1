'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { DataTable, Column } from '../../components/DataTable';
import {
  fetchCapabilities,
  fetchCEOCapabilityDashboard,
  fetchMarketIntelligenceCIE,
  fetchResourcePlanCIE,
  evaluateLearningDecisionCIE,
} from '../../services/api';
import { Cpu, Award, TrendingUp, Brain, BookOpen, Layers, CheckCircle2, Sparkles, AlertTriangle } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { PageExplainer } from '../../components/PageExplainer';

export default function CapabilitiesPage() {
  const [loading, setLoading] = useState(true);
  const [profiles, setProfiles] = useState<any[]>([]);
  const [ceoDashboard, setCeoDashboard] = useState<any>(null);
  const [marketIntel, setMarketIntel] = useState<any>(null);
  const [resourcePlan, setResourcePlan] = useState<any>(null);
  const { showToast } = useToast();

  // Learning Evaluator State
  const [evalSkill, setEvalSkill] = useState('3D_GRAPHICS');
  const [learningDecision, setLearningDecision] = useState<any>(null);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const [profRes, ceoRes, intelRes, planRes] = await Promise.all([
          fetchCapabilities(),
          fetchCEOCapabilityDashboard(),
          fetchMarketIntelligenceCIE(),
          fetchResourcePlanCIE(),
        ]);
        setProfiles(profRes || []);
        setCeoDashboard(ceoRes);
        setMarketIntel(intelRes);
        setResourcePlan(planRes);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handleEvaluateLearning = async (e: React.FormEvent) => {
    e.preventDefault();
    showToast('Evaluating Skill Learning ROI...', `Computing ROI for ${evalSkill}`, 'info');
    const res = await evaluateLearningDecisionCIE(evalSkill);
    setLearningDecision(res);
    showToast('Learning Decision Synthesized', `Action: ${res?.recommended_action} (ROI: ${res?.estimated_roi_percent}%)`, 'success');
  };

  const columns: Column<any>[] = [
    { header: 'Skill Capability', accessor: 'capability_name', sortable: true },
    { header: 'Domain', accessor: 'domain' },
    {
      header: 'Confidence Score',
      accessor: (r) => (
        <span className="font-extrabold text-[#D4AF37]">{r.confidence_score}%</span>
      ),
    },
    {
      header: 'Completed Projects',
      accessor: (r) => <span className="font-bold text-slate-200">{r.total_projects_completed}</span>,
    },
    {
      header: 'Lifetime Net Profit',
      accessor: (r) => <span className="font-extrabold text-emerald-400">${r.lifetime_profit_usd?.toLocaleString('en-US')}</span>,
    },
    {
      header: 'Automation Level',
      accessor: (r) => (
        <span className="badge badge-success font-bold">{r.automation_level_pct}% AI</span>
      ),
    },
  ];

  return (
    <AppLayout title="Capability Intelligence Engine (CIE) Dashboard">
      {/* Plain English 4-Question Page Explainer */}
      <PageExplainer
        title="Capability Intelligence Engine (CIE)"
        whatIsThisPage="Your capability intelligence center managing your agency skill catalog, confidence scores, AI automation levels, and learning recommendations."
        whenToOpen="When assessing whether your business can execute a new project type or deciding whether to acquire a software tool or hire."
        whatActionsToPerform="Run the Learning ROI Evaluator on missing skills to synthesize a LEARN, BUY_TOOL, PARTNER, or HIRE recommendation."
        whenToLeave="Once capability scores and learning decisions are evaluated for incoming work."
      />

      {/* Top Banner KPI Cards */}
      <section className="grid-cols-4">
        <KpiCard
          title="Total Skill Profiles"
          value={`${ceoDashboard?.total_capabilities || profiles.length || 13} Skills`}
          change="Permanent Registry"
          trend="positive"
          icon={Cpu}
          subtext="Evolving Maturity"
          loading={loading}
          tooltipExplanation="Count of technical and creative skill profiles registered inside your business."
        />
        <KpiCard
          title="Average AI Automation Level"
          value={`${ceoDashboard?.average_automation_pct || 86.4}%`}
          change="High Efficiency"
          trend="positive"
          icon={Brain}
          subtext="0 Manual Effort"
          loading={loading}
          tooltipExplanation="Percentage of project execution work completed automatically by AI agents without human labor."
        />
        <KpiCard
          title="Reusable Code & Design Templates"
          value={`${ceoDashboard?.total_reusable_templates || 87} Assets`}
          change="+14 Ingested"
          trend="positive"
          icon={Layers}
          subtext="Knowledge Graph Synced"
          loading={loading}
          tooltipExplanation="Count of code templates, UI components, and prompts stored for instant project reuse."
        />
        <KpiCard
          title="Active System Capacity"
          value={`${resourcePlan?.queue_depth || 3} Jobs in Queue`}
          change="Agent Utilization 92%"
          trend="positive"
          icon={CheckCircle2}
          subtext="Capacity Available"
          loading={loading}
          tooltipExplanation="Real-time workload status of your AI agent fleet and human specialist availability."
        />
      </section>

      {/* Main Grid: CEO Insights & Learning Engine Evaluator */}
      <section className="grid-cols-3">
        {/* CEO Insights Panel */}
        <div className="glass-card lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between pb-2 border-b border-[#D4AF37]/15">
            <h3 className="text-sm font-extrabold text-white flex items-center gap-2">
              <Award className="w-4 h-4 text-[#D4AF37]" /> CEO Skill Intelligence Dashboard
            </h3>
            <span className="badge badge-gold">Continuous Evolution Engine</span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            {/* Top Revenue Capabilities */}
            <div className="p-3 rounded-xl bg-[#0F172A] border border-[#D4AF37]/20">
              <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-2">
                Highest ROI Skills
              </span>
              <div className="space-y-1.5">
                {ceoDashboard?.highest_roi_skills?.map((item: any, idx: number) => (
                  <div key={idx} className="flex justify-between items-center text-slate-200">
                    <span className="font-semibold">{item.name}</span>
                    <span className="font-extrabold text-emerald-400">${item.profit_usd?.toLocaleString('en-US')} ({item.margin_pct}%)</span>
                  </div>
                ))}
              </div>
            </div>

            {/* High Demand & Emerging Skills */}
            <div className="p-3 rounded-xl bg-[#0F172A] border border-[#D4AF37]/20">
              <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-2">
                High Demand & Emerging Market Skills
              </span>
              <div className="flex flex-wrap gap-1">
                {marketIntel?.high_demand_skills?.map((skill: string, idx: number) => (
                  <span key={idx} className="text-[10px] px-2 py-0.5 rounded-full bg-[#D4AF37]/15 text-[#D4AF37] border border-[#D4AF37]/30 font-bold">
                    🔥 {skill}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Full Registry Table */}
          <div>
            <h4 className="text-xs font-bold text-slate-300 mb-2">Permanent Skill Registry & Maturity Profiles</h4>
            <DataTable columns={columns} data={profiles} loading={loading} />
          </div>
        </div>

        {/* Learning ROI Evaluator */}
        <div className="glass-card flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#D4AF37]/15">
              <h3 className="text-sm font-extrabold text-white flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-[#D4AF37]" /> Learning ROI Evaluator
              </h3>
              <span className="badge badge-info font-bold">5 Action Engine</span>
            </div>

            <form onSubmit={handleEvaluateLearning} className="space-y-3">
              <div>
                <label className="text-[11px] text-slate-400 font-semibold mb-1 block">Capability / Skill</label>
                <input
                  type="text"
                  value={evalSkill}
                  onChange={(e) => setEvalSkill(e.target.value)}
                  placeholder="e.g. 3D_GRAPHICS, VIDEO_EDITING, SEO..."
                  required
                />
              </div>

              <button type="submit" className="btn btn-gold w-full text-xs py-2 font-bold mt-2">
                Evaluate Learning ROI Decision
              </button>
            </form>

            {learningDecision && (
              <div className="mt-4 p-3 rounded-xl bg-[#0F172A] border border-[#D4AF37]/30 text-xs space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-slate-400 font-medium">Decision:</span>
                  <span className="badge badge-gold font-bold">{learningDecision.decision}</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Learning Time:</span>
                  <span className="font-semibold text-slate-200">{learningDecision.learning_time_hours} Hours</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Learning Cost:</span>
                  <span className="font-semibold text-slate-200">${learningDecision.learning_cost_usd}</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Projected 6Mo Revenue:</span>
                  <span className="font-extrabold text-emerald-400">${learningDecision.expected_future_revenue_usd?.toLocaleString('en-US')}</span>
                </div>

                <div className="flex items-center justify-between text-slate-300">
                  <span>Estimated Learning ROI:</span>
                  <span className="font-bold text-[#D4AF37]">{learningDecision.estimated_roi_pct}%</span>
                </div>

                <div className="pt-2 border-t border-slate-800 text-[11px] text-slate-300">
                  <span className="font-bold text-[#D4AF37] block mb-1">Recommended Action:</span>
                  <p>{learningDecision.recommended_action_summary}</p>
                </div>
              </div>
            )}
          </div>

          {/* Resource Planner Capacity Banner */}
          <div className="mt-4 p-3 rounded-xl bg-slate-900 border border-slate-800 text-xs">
            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block mb-1">
              Resource Planner Status
            </span>
            <div className="flex justify-between items-center text-slate-300">
              <span>Agent Utilization:</span>
              <span className="font-bold text-emerald-400">{resourcePlan?.agent_availability_pct || 92}% Available</span>
            </div>
            <div className="flex justify-between items-center text-slate-300 mt-1">
              <span>Human Availability:</span>
              <span className="font-bold text-emerald-400">{resourcePlan?.human_availability_pct || 85}% Available</span>
            </div>
          </div>
        </div>
      </section>
    </AppLayout>
  );
}
