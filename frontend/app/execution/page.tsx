'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { DataTable, Column } from '../../components/DataTable';
import { Play, Cpu, CheckCircle2, ShieldCheck } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { LiveExecutionFeed } from '../../components/LiveExecutionFeed';
import { fetchExecutions, createExecution, startExecution, fetchWaveHealth } from '../../services/api';

export default function ExecutionPage() {
  const [loading, setLoading] = useState(true);
  const [executing, setExecuting] = useState(false);
  const [tasks, setTasks] = useState<any[]>([]);
  const [activeTaskId, setActiveTaskId] = useState<string>('global');
  const [wave5Health, setWave5Health] = useState<any>(null);
  const { showToast } = useToast();

  const loadExecutions = async () => {
    setLoading(true);
    try {
      const [execRes, w5Res] = await Promise.all([
        fetchExecutions().catch(() => ({ items: [] })),
        fetchWaveHealth(5).catch(() => null),
      ]);
      const items = execRes?.items || execRes || [];
      setTasks(Array.isArray(items) ? items : []);
      if (Array.isArray(items) && items.length > 0) {
        setActiveTaskId(items[0].id || items[0].execution_id || 'global');
      }
      setWave5Health(w5Res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadExecutions();
  }, []);

  const handleLaunch = async () => {
    setExecuting(true);
    try {
      const created = await createExecution({
        proposal_id: `prop_ui_${Date.now()}`,
        opportunity_id: `opp_ui_${Date.now()}`,
        title: 'AMMOS V1 Autonomous Execution Run',
        required_skills: ['python', 'fastapi'],
      });
      const execId = created?.id || created?.execution_id;
      if (execId) {
        setActiveTaskId(execId);
        await startExecution(execId);
        showToast('Execution Started', `Live execution ${execId} queued and started.`, 'success');
      }
      await loadExecutions();
    } catch (err: any) {
      showToast('Execution Failed', err?.response?.data?.detail || err?.message || 'Backend execution failed.', 'error');
    } finally {
      setExecuting(false);
    }
  };

  const columns: Column<any>[] = [
    { header: 'Execution ID', accessor: (r) => r.id || r.execution_id },
    { header: 'Title', accessor: (r) => r.title || r.name || 'Execution Job', sortable: true },
    { header: 'Status', accessor: (r) => <span className="badge badge-info">{r.status || 'QUEUED'}</span> },
    { header: 'Progress', accessor: (r) => `${r.progress_percent ?? 0}%` },
  ];

  return (
    <AppLayout title="Autonomous Execution Runner">
      <section className="grid-cols-4">
        <KpiCard title="Tracked Executions" value={loading ? '...' : `${tasks.length}`} change="Live API" trend="positive" icon={Cpu} />
        <KpiCard title="Engine Status" value={wave5Health?.status || 'UNKNOWN'} change="Wave 5" trend="positive" icon={Play} />
        <KpiCard title="Completed Jobs" value={`${tasks.filter((t) => t.status === 'COMPLETED').length}`} change="Verified" trend="positive" icon={CheckCircle2} />
        <KpiCard title="AI Provider" value="Ollama Local" change="Configured" trend="positive" icon={ShieldCheck} />
      </section>

      <section className="grid-cols-3">
        <div className="glass-card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Autonomous Execution Trigger</h3>
          <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginBottom: '1.25rem' }}>
            Creates and starts a real backend execution job streamed over WebSockets.
          </p>

          <button onClick={handleLaunch} disabled={executing} className="btn btn-primary" style={{ width: '100%', padding: '0.75rem' }}>
            <Play className="w-4 h-4" /> {executing ? 'Creating & Starting Execution...' : 'Start Backend Execution'}
          </button>
        </div>

        <div className="lg:col-span-2">
          <LiveExecutionFeed taskId={activeTaskId} initialLogs={[]} />
        </div>
      </section>

      <section className="glass-card">
        <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Execution Task Queue</h3>
        <DataTable columns={columns} data={tasks} />
      </section>
    </AppLayout>
  );
}