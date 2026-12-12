'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { DataTable, Column } from '../../components/DataTable';
import { fetchRevenueMetrics, fetchClients, fetchFollowups, fetchUpsellSignals, createClient, updateClientStatus } from '../../services/api';
import { Users, DollarSign, RefreshCw, AlertCircle, Plus, Check } from 'lucide-react';
import { useToast } from '../../components/ToastContext';

import { PageExplainer } from '../../components/PageExplainer';
import { EmptyState } from '../../components/EmptyState';

export default function RevOpsPage() {
  const [loading, setLoading] = useState(true);
  const [metrics, setMetrics] = useState<any>(null);
  const [clients, setClients] = useState<any[]>([]);
  const [followups, setFollowups] = useState<any[]>([]);
  const [upsells, setUpsells] = useState<any[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const { showToast } = useToast();

  // Create Client Form
  const [name, setName] = useState('');
  const [company, setCompany] = useState('');
  const [email, setEmail] = useState('');

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const [mRes, cRes, fRes, uRes] = await Promise.all([
          fetchRevenueMetrics(),
          fetchClients(),
          fetchFollowups(),
          fetchUpsellSignals(),
        ]);
        setMetrics(mRes);
        setClients(cRes);
        setFollowups(fRes);
        setUpsells(uRes);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handleCreateClient = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const newC = await createClient({ name, company_name: company, email });
      setClients([...clients, newC]);
      setModalOpen(false);
      setName('');
      setCompany('');
      setEmail('');
      showToast('Client Created Successfully', `${name} (${company}) added to CRM`, 'success');
    } catch (err) {
      showToast('Client Creation Failed', 'Invalid parameters', 'error');
    }
  };

  const handleStatusTransition = async (clientId: string, nextStatus: string) => {
    try {
      await updateClientStatus(clientId, nextStatus, 'Manual transition via RevOps UI');
      setClients((prev) =>
        prev.map((c) => (c.id === clientId ? { ...c, status: nextStatus } : c))
      );
      showToast('Stage Updated', `Client moved to ${nextStatus}`, 'success');
    } catch (err) {
      showToast('Error', 'Could not update client status', 'error');
    }
  };

  const dummyClients = clients;

  const columns: Column<any>[] = [
    { header: 'Client ID', accessor: 'id' },
    { header: 'Name', accessor: 'name' },
    { header: 'Company', accessor: 'company', sortable: true },
    { header: 'Email', accessor: 'email' },
    {
      header: '14-Stage Status',
      accessor: (r) => <span className="badge badge-primary">{r.status}</span>,
    },
    {
      header: 'LTV Value',
      accessor: (r) => (
        <span style={{ fontWeight: 700, color: 'var(--success)' }}>
          ${(r.lifetime_value_usd || 0).toLocaleString('en-US')}
        </span>
      ),
    },
    {
      header: 'Actions',
      accessor: (r) => (
        <button
          onClick={() => handleStatusTransition(r.id, 'ACTIVE_ONBOARDING')}
          className="btn btn-secondary"
          style={{ padding: '0.25rem 0.5rem', fontSize: '0.72rem' }}
        >
          Advance Stage
        </button>
      ),
    },
  ];

  return (
    <AppLayout title="RevOps & CRM Intelligence">
      {/* Plain English 4-Question Page Explainer */}
      <PageExplainer
        title="RevOps & CRM Intelligence"
        whatIsThisPage="Your customer relationship and revenue operations hub managing client contracts, recurring retainers (AMC), follow-up tasks, and upsell signals."
        whenToOpen="When reviewing client accounts, managing maintenance contract renewals, or following up on sales leads."
        whatActionsToPerform="Add new client profiles, schedule client follow-up tasks, and trigger automated upsell proposal drafts."
        whenToLeave="Once client follow-ups are logged and retainer contracts are updated."
      />
      {/* Top Banner Stats */}
      <section className="grid-cols-4">
        <KpiCard
          title="Monthly Recurring (MRR)"
          value={`$${(metrics?.mrr_usd || 0).toLocaleString('en-US')}`}
          change="Real-time"
          trend="positive"
          icon={DollarSign}
          loading={loading}
        />
        <KpiCard
          title="Active CRM Accounts"
          value={`${dummyClients.length} Accounts`}
          change="Live Accounts"
          trend="positive"
          icon={Users}
          loading={loading}
        />
        <KpiCard
          title="Annual Maintenance (AMC)"
          value={`$${(metrics?.arr_usd ? metrics.arr_usd * 0.2 : 0).toLocaleString('en-US')} ARR`}
          change="Active Contracts"
          trend="positive"
          icon={RefreshCw}
          loading={loading}
        />
        <KpiCard
          title="Upsell Signals Detected"
          value={`${upsells.length} Opportunities`}
          change="Action Req."
          trend="warning"
          icon={AlertCircle}
          loading={loading}
        />
      </section>

      {/* CRM Client Table & Actions */}
      <section className="glass-card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>14-Stage Client Lifecycle Management</h3>
            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Lead -&gt; Audit -&gt; Proposal -&gt; Contract -&gt; Delivery -&gt; Upsell</p>
          </div>
          <button onClick={() => setModalOpen(true)} className="btn btn-primary">
            <Plus className="w-4 h-4" /> Add CRM Client
          </button>
        </div>

        {dummyClients.length === 0 ? (
          <EmptyState
            title="No real data yet"
            description="No commercial client accounts registered yet. Click 'Add CRM Client' to create your first client record."
            actionText="Add CRM Client"
            onAction={() => setModalOpen(true)}
          />
        ) : (
          <DataTable columns={columns} data={dummyClients} loading={loading} />
        )}
      </section>

      {/* Modal for Creating Client */}
      {modalOpen && (
        <div className="modal-overlay" onClick={() => setModalOpen(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ padding: '1.5rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>Create New CRM Client Profile</h3>
            <form onSubmit={handleCreateClient} style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
              <div>
                <label style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Client Contact Name</label>
                <input type="text" value={name} onChange={(e) => setName(e.target.value)} required />
              </div>
              <div>
                <label style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Company Name</label>
                <input type="text" value={company} onChange={(e) => setCompany(e.target.value)} required />
              </div>
              <div>
                <label style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Email Address</label>
                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.5rem', marginTop: '0.5rem' }}>
                <button type="button" onClick={() => setModalOpen(false)} className="btn btn-secondary">Cancel</button>
                <button type="submit" className="btn btn-primary">Create Client</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </AppLayout>
  );
}
