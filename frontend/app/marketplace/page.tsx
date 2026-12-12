'use client';

import React, { useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { ShoppingBag, Download, Cpu, ShieldCheck, Search } from 'lucide-react';
import { useToast } from '../../components/ToastContext';

export default function MarketplacePage() {
  const [searchTerm, setSearchTerm] = useState('');
  const { showToast } = useToast();

  const skills = [
    { id: 'sk_1', name: 'FastAPI Microservice Generator', category: 'Backend Engine', rating: 4.9, downloads: 1420, price: 'FREE' },
    { id: 'sk_2', name: 'PostgreSQL Auto-Migration Suite', category: 'Database', rating: 4.8, downloads: 980, price: 'FREE' },
    { id: 'sk_3', name: 'Client Psychology Analyzer V2', category: 'RevOps', rating: 5.0, downloads: 650, price: 'ENTERPRISE' },
    { id: 'sk_4', name: 'Ollama LLM Orchestrator', category: 'AI Ops', rating: 4.9, downloads: 2100, price: 'FREE' },
    { id: 'sk_5', name: 'Automated QA & Security Audit', category: 'Delivery', rating: 4.7, downloads: 830, price: 'FREE' },
    { id: 'sk_6', name: '14-Stage CRM Pipeline Workflow', category: 'Sales', rating: 4.9, downloads: 1250, price: 'FREE' },
  ];

  const filtered = skills.filter((s) =>
    s.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    s.category.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleInstall = (skillName: string) => {
    showToast('Installing Capability...', `${skillName} added to agent runtime`, 'success');
  };

  return (
    <AppLayout title="Capability & Agent Marketplace">
      {/* Top Banner Stats */}
      <section className="grid-cols-4">
        <KpiCard title="Available Capability Packages" value="28 Modules" change="Native" trend="positive" icon={ShoppingBag} />
        <KpiCard title="Active Installed Skills" value="18 Active" change="Verified" trend="positive" icon={Cpu} />
        <KpiCard title="Total Downloads" value="7,230" change="+12.4% MoM" trend="positive" icon={Download} />
        <KpiCard title="Security Compliance" value="100% Passed" change="Audit Ready" trend="positive" icon={ShieldCheck} />
      </section>

      {/* Search & Filter */}
      <section className="glass-card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', marginBottom: '1.25rem' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>AMMOS Module & Skill Registry</h3>
          <div style={{ position: 'relative', width: '320px' }}>
            <Search className="w-4 h-4" style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search skills, tools, or agents..."
              style={{ paddingLeft: '2.1rem' }}
            />
          </div>
        </div>

        {/* Skills Cards Grid */}
        <div className="grid-cols-3">
          {filtered.map((item) => (
            <div key={item.id} style={{ background: 'var(--bg-input)', padding: '1.2rem', borderRadius: '12px', border: '1px solid var(--border-subtle)', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span className="badge badge-info">{item.category}</span>
                  <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--success)' }}>{item.price}</span>
                </div>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: '0.4rem' }}>{item.name}</h4>
                <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
                  Enterprise agent capability extension for autonomous execution workflows.
                </p>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: '0.75rem', borderTop: '1px solid var(--border-subtle)' }}>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-subtle)' }}>★ {item.rating} ({item.downloads} installs)</span>
                <button onClick={() => handleInstall(item.name)} className="btn btn-primary" style={{ padding: '0.35rem 0.75rem', fontSize: '0.75rem' }}>
                  Install
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </AppLayout>
  );
}
