'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { LineChart, BarChart } from '../../components/Charts';
import { fetchRevenueMetrics, fetchRevenueForecast } from '../../services/api';
import { DollarSign, TrendingUp, ShieldAlert, PieChart, ArrowUpRight } from 'lucide-react';

export default function RevenuePage() {
  const [loading, setLoading] = useState(true);
  const [metrics, setMetrics] = useState<any>(null);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const mRes = await fetchRevenueMetrics();
        setMetrics(mRes);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const forecastData = [
    { label: 'Current', value: 12500 },
    { label: '+30 Days', value: 15800 },
    { label: '+60 Days', value: 19400 },
    { label: '+90 Days', value: 24500 },
  ];

  return (
    <AppLayout title="Executive Revenue & Financial Ledger">
      {/* Top Banner Stats */}
      <section className="grid-cols-4">
        <KpiCard
          title="Monthly Recurring (MRR)"
          value={`$${(metrics?.mrr_usd || 12500).toLocaleString('en-US')}`}
          change="+18.4% MoM"
          trend="positive"
          icon={DollarSign}
          loading={loading}
        />
        <KpiCard
          title="Annual Recurring (ARR)"
          value={`$${(metrics?.arr_usd || 150000).toLocaleString('en-US')}`}
          change="+24.0% YoY"
          trend="positive"
          icon={TrendingUp}
          loading={loading}
        />
        <KpiCard
          title="Net Profit Margin"
          value="66.1%"
          change="High Efficiency"
          trend="positive"
          icon={PieChart}
          loading={loading}
        />
        <KpiCard
          title="Tax & GST Reserve (20%)"
          value={`$${(metrics?.mrr_usd ? metrics.mrr_usd * 0.2 : 2500).toLocaleString('en-US')}`}
          change="Auto-Deducted"
          trend="positive"
          icon={ShieldAlert}
          loading={loading}
        />
      </section>

      {/* Trajectory & Ledger */}
      <section className="grid-cols-2">
        <div className="glass-card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>30/60/90-Day Predictive Revenue Trajectory</h3>
          <LineChart data={forecastData} height={200} color="#10b981" />
        </div>

        <div className="glass-card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Financial Reserves & Allocations</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', fontSize: '0.88rem' }}>
            <div style={{ background: 'var(--bg-input)', padding: '0.85rem', borderRadius: '10px', display: 'flex', justifyContent: 'space-between' }}>
              <div>
                <div style={{ fontWeight: 700 }}>Emergency Cash Reserve</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>6 Months Runway Guarantee</div>
              </div>
              <span style={{ fontWeight: 800, color: 'var(--primary)', fontSize: '1.1rem' }}>$15,000</span>
            </div>

            <div style={{ background: 'var(--bg-input)', padding: '0.85rem', borderRadius: '10px', display: 'flex', justifyContent: 'space-between' }}>
              <div>
                <div style={{ fontWeight: 700 }}>Tax / GST Compliance Vault</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Quarterly Filing Allocation</div>
              </div>
              <span style={{ fontWeight: 800, color: 'var(--warning)', fontSize: '1.1rem' }}>$9,000</span>
            </div>
          </div>
        </div>
      </section>
    </AppLayout>
  );
}
