'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { DataTable, Column } from '../../components/DataTable';
import { FileText, Sparkles, Sliders } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { PageExplainer } from '../../components/PageExplainer';
import { fetchProposals, generateProposal } from '../../services/api';

export default function ProposalsPage() {
  const [clientName, setClientName] = useState('');
  const [dealAmount, setDealAmount] = useState(5000);
  const [submitting, setSubmitting] = useState(false);
  const [proposals, setProposals] = useState<any[]>([]);
  const [generatedDoc, setGeneratedDoc] = useState<string | null>(null);
  const { showToast } = useToast();

  const loadProposals = async () => {
    try {
      const res = await fetchProposals();
      setProposals(Array.isArray(res?.items) ? res.items : Array.isArray(res) ? res : []);
    } catch {
      setProposals([]);
    }
  };

  useEffect(() => {
    loadProposals();
  }, []);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!clientName) return;
    setSubmitting(true);
    try {
      const res = await generateProposal({
        title: `Proposal for ${clientName}`,
        client_id: clientName,
        budget_usd: dealAmount,
      });
      setGeneratedDoc(JSON.stringify(res?.document || res, null, 2));
      showToast('Proposal Generated', 'Persisted via /api/v4/proposals/generate', 'success');
      await loadProposals();
    } catch (err: any) {
      showToast('Generation Failed', err?.response?.data?.detail || err?.message || 'Backend error.', 'error');
    } finally {
      setSubmitting(false);
    }
  };

  const columns: Column<any>[] = [
    { header: 'Proposal ID', accessor: 'id' },
    { header: 'Title', accessor: 'title' },
    { header: 'Client', accessor: 'client_id' },
    { header: 'Status', accessor: (r) => <span className="badge badge-warning">{r.status}</span> },
  ];

  return (
    <AppLayout title="AI Proposals & Negotiation">
      <PageExplainer
        title="AI Proposals"
        whatIsThisPage="Generate and manage live proposals via /api/v4/proposals."
        whenToOpen="When preparing a client proposal from an approved opportunity."
        whatActionsToPerform="Submit client parameters to generate a real backend proposal."
        whenToLeave="Once proposal is submitted for Level-4 CEO approval."
      />
      <section className="grid-cols-3">
        <KpiCard title="Total Proposals" value={`${proposals.length}`} change="Live API" trend="positive" icon={FileText} />
        <KpiCard title="Draft Budget" value={`$${dealAmount.toLocaleString('en-US')}`} change="Configurable" trend="positive" icon={Sparkles} />
        <KpiCard title="Approval Gate" value="CEO Required" change="Level 4" trend="positive" icon={Sliders} />
      </section>

      <section className="glass-card space-y-4">
        <form onSubmit={handleGenerate} className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
          <div>
            <label className="block text-xs font-bold text-slate-300 mb-1">Client ID / Name</label>
            <input
              type="text"
              value={clientName}
              onChange={(e) => setClientName(e.target.value)}
              required
              placeholder="e.g. Acme Corp"
              className="w-full px-3 py-2 bg-[#0F172A] border border-slate-700 rounded-xl text-xs text-white"
            />
          </div>
          <div>
            <label className="block text-xs font-bold text-slate-300 mb-1">Budget (USD)</label>
            <input
              type="number"
              value={dealAmount}
              onChange={(e) => setDealAmount(Number(e.target.value))}
              className="w-full px-3 py-2 bg-[#0F172A] border border-slate-700 rounded-xl text-xs text-white"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn btn-primary py-2.5 text-xs font-bold">
            {submitting ? 'Generating...' : 'Generate Proposal'}
          </button>
        </form>
        {generatedDoc && (
          <pre className="p-3 bg-[#08111F] rounded-xl text-xs text-slate-300 overflow-x-auto">{generatedDoc}</pre>
        )}
      </section>

      <section className="glass-card">
        <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Proposals Registry</h3>
        <DataTable columns={columns} data={proposals} />
      </section>
    </AppLayout>
  );
}