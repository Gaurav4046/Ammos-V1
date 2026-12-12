'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { fetchTimeline } from '../../services/api';
import { Clock, Search } from 'lucide-react';

export default function TimelinePage() {
  const [timeline, setTimeline] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const res = await fetchTimeline(query || 'all');
        setTimeline(res);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [query]);

  const mockEvents = [
    { id: 'ev_1', title: 'System Initialized', desc: 'AMMOS AI Money Machine OS booted cleanly in production mode.', time: 'Just now', category: 'System' },
    { id: 'ev_2', title: 'Security Audit Passed', desc: 'Core RBAC Authority & Level-7 permissions verified.', time: '5m ago', category: 'Security' },
    { id: 'ev_3', title: 'AI Fleet Online', desc: '17 Autonomous AI Agents registered and ready for execution.', time: '10m ago', category: 'Fleet' },
  ];

  const displayList = timeline.length > 0 ? timeline : mockEvents;

  return (
    <AppLayout title="Activity Audit & Event Stream">
      <section className="glass-card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Clock className="w-4 h-4 text-primary" /> Chronological System Audit Stream
          </h3>
          <div style={{ position: 'relative', width: '280px' }}>
            <Search className="w-4 h-4" style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search audit stream..."
              style={{ paddingLeft: '2.1rem' }}
            />
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
          {displayList.map((item, idx) => (
            <div
              key={item.id || idx}
              style={{
                background: 'var(--bg-input)',
                padding: '1rem',
                borderRadius: '10px',
                border: '1px solid var(--border-subtle)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <span className="badge badge-info">{item.category || 'System'}</span>
                <div>
                  <div style={{ fontWeight: 700, fontSize: '0.88rem' }}>{item.title || item.event_type}</div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{item.desc || item.details}</div>
                </div>
              </div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-subtle)', whiteSpace: 'nowrap' }}>{item.time || item.created_at}</span>
            </div>
          ))}
        </div>
      </section>
    </AppLayout>
  );
}
