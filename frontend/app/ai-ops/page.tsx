'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { DataTable, Column } from '../../components/DataTable';
import { fetchCapabilities, fetchRegisteredAgents, fetchHealthStatus, fetchWaveHealth } from '../../services/api';
import { Bot, Cpu, Zap, Activity } from 'lucide-react';

export default function AIOpsPage() {
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [capabilities, setCapabilities] = useState<any[]>([]);
  const [agents, setAgents] = useState<any[]>([]);
  const [health, setHealth] = useState<any>(null);
  const [wave1Health, setWave1Health] = useState<any>(null);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      setErrorMsg(null);
      try {
        const [capsRes, agentsRes, hRes, w1Res] = await Promise.all([
          fetchCapabilities().catch(() => []),
          fetchRegisteredAgents().catch(() => ({ agents: [] })),
          fetchHealthStatus().catch(() => null),
          fetchWaveHealth(1).catch(() => null),
        ]);
        setCapabilities(Array.isArray(capsRes) ? capsRes : []);
        setAgents(Array.isArray(agentsRes?.agents) ? agentsRes.agents : []);
        setHealth(hRes);
        setWave1Health(w1Res);
      } catch (err: any) {
        setErrorMsg(err?.message || 'Failed to load AI Ops telemetry.');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const columns: Column<any>[] = [
    { header: 'Agent ID', accessor: 'agent_id' },
    { header: 'Role', accessor: 'role', sortable: true },
    { header: 'Provider / Model', accessor: (r) => `${r.provider || 'ollama'} (${r.model || 'qwen2.5:7b'})` },
    { header: 'Status', accessor: (r) => <span className={`badge ${r.status === 'READY' || r.status === 'ACTIVE' ? 'badge-success' : 'badge-warning'}`}>{r.status}</span> },
  ];

  return (
    <AppLayout title="AI Ops & Agent Runtime Monitor">
      {errorMsg && (
        <div className="p-3 mb-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs">{errorMsg}</div>
      )}
      <section className="grid-cols-4">
        <KpiCard title="Registered V1 Agents" value={loading ? '...' : `${agents.length}`} change="Live Registry" trend="positive" icon={Bot} />
        <KpiCard title="API Health" value={health?.status || 'UNKNOWN'} change={health ? 'Connected' : 'Offline'} trend="positive" icon={Cpu} />
        <KpiCard title="Wave 1 Components" value={wave1Health ? `${wave1Health.healthy_count}/${wave1Health.component_count}` : 'N/A'} change="Live Probe" trend="positive" icon={Zap} />
        <KpiCard title="Capability Profiles" value={loading ? '...' : `${capabilities.length}`} change="CIE Active" trend="positive" icon={Activity} />
      </section>

      <section className="glass-card">
        <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Registered AI Agent Fleet</h3>
        <DataTable columns={columns} data={agents} />
      </section>
    </AppLayout>
  );
}
