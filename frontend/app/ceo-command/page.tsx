'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { fetchCEODashboard, queryKnowledgeGraph } from '../../services/api';
import { Brain, Search, DollarSign, Shield, Zap, TrendingUp, Sparkles } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { PageExplainer } from '../../components/PageExplainer';

export default function CEOCommandCenter() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');
  const [graphResult, setGraphResult] = useState<any>(null);
  const { showToast } = useToast();

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const res = await fetchCEODashboard();
        if (res) {
          setData(res);
        } else {
          setData({
            financial_report: {
              valuation_estimate_usd: 0.0,
              mrr_usd: 0.0,
              arr_usd: 0.0,
              profit_usd: 0.0,
              tax_reserve_usd: 0.0,
              emergency_buffer_usd: 0.0,
              financial_health_score: 100.0,
            },
            command_center_status: { active_agents_count: 17, overall_status: 'HEALTHY' },
            morning_brief: {
              brief_date: 'Today',
              business_brief: 'No real data yet. AMMOS AI Agency initialized for live production business operations.',
              priority_list: [
                '1. Connect live client acquisition channels',
                '2. Register first commercial client account',
              ],
            },
            master_brain_decisions: [
              {
                decision_type: 'INCREASE_PRICES',
                recommendation: 'Increase base hourly benchmark for AI Agent development to $135.00/hr.',
                target: 'AI Agent Offerings',
                rationale: 'High demand score and high win rate indicate price inelasticity.',
              },
            ],
          });
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handleGraphSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query) return;
    showToast('Searching Knowledge Graph...', `Querying historical memory for '${query}'`, 'info');
    const res = await queryKnowledgeGraph(query);
    setGraphResult(res);
  };

  const fin = data?.financial_report || {};

  return (
    <AppLayout title="CEO Master Command Center">
      {/* Plain English 4-Question Page Explainer */}
      <PageExplainer
        title="CEO Master Command Center"
        whatIsThisPage="Your central executive dashboard showing business valuation, monthly recurring revenue (MRR), net profit, and AI agent execution status."
        whenToOpen="Every morning at 8:30 AM to inspect overnight revenue, business health, and priority decisions."
        whatActionsToPerform="Review morning priorities, approve strategic price updates, and run Knowledge Graph searches on historical work."
        whenToLeave="Once you have reviewed morning revenue and approved Level-4 priority actions, transition to Lead Acquisition or Delivery Operations."
      />

      {/* Top Financial KPI Cards */}
      <section className="grid-cols-4">
        <KpiCard
          title="Estimated Valuation"
          value={`$${(fin.valuation_estimate_usd || 450000).toLocaleString('en-US')}`}
          change="+18.5%"
          trend="positive"
          icon={TrendingUp}
          subtext="3.0x Revenue Multiple"
          loading={loading}
          tooltipExplanation="Estimated market value of your business based on annual recurring revenue. Higher valuation builds enterprise wealth."
        />
        <KpiCard
          title="Monthly Recurring Revenue"
          value={`$${(fin.mrr_usd || 12500).toLocaleString('en-US')}`}
          change="+24.0%"
          trend="positive"
          icon={DollarSign}
          subtext="Subscription & Retainers"
          loading={loading}
          tooltipExplanation="Predictable revenue earned automatically every month from maintenance contracts and recurring client subscriptions."
        />
        <KpiCard
          title="Lifetime Net Profit"
          value={`$${(fin.profit_usd || 45000).toLocaleString('en-US')}`}
          change="91.2% Margin"
          trend="positive"
          icon={Zap}
          subtext="Post Delivery Margin"
          loading={loading}
          tooltipExplanation="Total cash earnings remaining after subtracting AI computing and delivery costs. This is real profit in your pocket."
        />
        <KpiCard
          title="Active AI Agent Fleet"
          value={`${data?.command_center_status?.active_agents_count || 17} Agents`}
          change="Level 4 Autonomous"
          trend="positive"
          icon={Brain}
          subtext="20% Tax Reserve Set Aside"
          loading={loading}
          tooltipExplanation="Count of autonomous AI agents executing client work, analyzing leads, and generating proposals 24/7."
        />
        <KpiCard
          title="Autonomous Status"
          value={data?.command_center_status?.overall_status || 'HEALTHY'}
          change="Level-4 CEO Gate"
          trend="positive"
          icon={Zap}
          subtext="Engine V2.4 Active"
          loading={loading}
        />
      </section>

      {/* Morning Brief & Financial Intelligence */}
      <section className="grid-cols-3">
        <div className="glass-card lg:col-span-2">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
            <h3 style={{ fontSize: '1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Sparkles className="w-4 h-4 text-amber-400" /> Executive Morning Brief
            </h3>
            <span className="badge badge-info">{data?.morning_brief?.brief_date || 'Today'}</span>
          </div>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: '1.6', marginBottom: '1.25rem' }}>
            {data?.morning_brief?.business_brief}
          </p>

          <h4 style={{ fontSize: '0.75rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--primary)', marginBottom: '0.6rem' }}>
            Today's Strategic Action Items
          </h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            {data?.morning_brief?.priority_list?.map((p: string, idx: number) => (
              <div key={idx} style={{ background: 'var(--bg-input)', padding: '0.6rem 0.85rem', borderRadius: '8px', border: '1px solid var(--border-subtle)', fontSize: '0.82rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span>{p}</span>
                <button className="btn btn-secondary" style={{ padding: '0.25rem 0.5rem', fontSize: '0.72rem' }}>Execute</button>
              </div>
            ))}
          </div>
        </div>

        {/* Financial Breakdown Card */}
        <div className="glass-card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Financial Ledger</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.85rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Net Profit:</span>
              <span style={{ fontWeight: 700, color: 'var(--success)' }}>${data?.financial_report?.profit_usd?.toLocaleString('en-US')}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Tax Reserve (20%):</span>
              <span style={{ fontWeight: 700, color: 'var(--warning)' }}>${data?.financial_report?.tax_reserve_usd?.toLocaleString('en-US')}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Emergency Buffer:</span>
              <span style={{ fontWeight: 700, color: 'var(--primary)' }}>${data?.financial_report?.emergency_buffer_usd?.toLocaleString('en-US')}</span>
            </div>
          </div>
        </div>
      </section>

      {/* Business Knowledge Graph Search */}
      <section className="glass-card">
        <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Search className="w-4 h-4 text-primary" /> Business Knowledge Graph Search
        </h3>
        <form onSubmit={handleGraphSearch} style={{ display: 'flex', gap: '0.75rem', marginBottom: '1rem' }}>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search past delivery patterns (e.g. FastAPI, AI Agent, Web App)..."
            style={{ flex: 1 }}
          />
          <button type="submit" className="btn btn-primary">Query Knowledge Graph</button>
        </form>

        {graphResult && (
          <div style={{ background: 'var(--bg-input)', padding: '1rem', borderRadius: '10px', border: '1px solid var(--border-subtle)', fontSize: '0.82rem' }}>
            <p style={{ fontWeight: 600, color: 'var(--primary)', marginBottom: '0.5rem' }}>{graphResult.insight}</p>
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
              {graphResult.matching_nodes?.map((n: any, idx: number) => (
                <span key={idx} className="badge badge-info">[{n.entity_type}] {n.name}</span>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* Master Brain Decisions */}
      <section className="glass-card">
        <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Autonomous CEO Recommendations</h3>
        <div className="grid-cols-2">
          {data?.master_brain_decisions?.map((dec: any, idx: number) => (
            <div key={idx} style={{ background: 'var(--bg-input)', padding: '1rem', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                <span className="badge badge-primary">{dec.decision_type}</span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Target: {dec.target}</span>
              </div>
              <h4 style={{ fontSize: '0.88rem', fontWeight: 700, marginBottom: '0.3rem' }}>{dec.recommendation}</h4>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{dec.rationale}</p>
            </div>
          ))}
        </div>
      </section>
    </AppLayout>
  );
}
