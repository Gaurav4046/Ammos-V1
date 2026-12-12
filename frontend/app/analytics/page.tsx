'use client';

import React, { useEffect, useState } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { BarChart, LineChart } from '../../components/Charts';
import { fetchCEOAnalytics, fetchCEOFinancials, fetchCEOPredictions } from '../../services/api';
import { BarChart3, TrendingUp, Cpu, Award } from 'lucide-react';

export default function AnalyticsPage() {
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [analytics, setAnalytics] = useState<any>(null);
  const [financials, setFinancials] = useState<any>(null);
  const [predictions, setPredictions] = useState<any>(null);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      setErrorMsg(null);
      try {
        const [aRes, fRes, pRes] = await Promise.all([
          fetchCEOAnalytics(),
          fetchCEOFinancials(),
          fetchCEOPredictions(),
        ]);
        setAnalytics(aRes);
        setFinancials(fRes);
        setPredictions(pRes);
      } catch (err: any) {
        setErrorMsg(err?.response?.data?.message || err?.message || 'Unable to load analytics from backend.');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const marginSeries = (analytics?.top_performing_niches || []).map((n: any) => ({
    label: n.niche || n.category || 'Niche',
    value: Number(n.margin_pct || n.profit_margin || 0),
  }));

  const forecastSeries = (predictions?.revenue_forecasts || []).map((f: any) => ({
    label: f.period || 'Forecast',
    value: Number(f.predicted_value_usd || 0),
  }));

  return (
    <AppLayout title="Business Intelligence Analytics">
      {errorMsg && (
        <div className="p-3 mb-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs">{errorMsg}</div>
      )}
      <section className="grid-cols-4">
        <KpiCard
          title="Net Margin"
          value={loading ? '...' : `${financials?.profit_margin_pct ?? 0}%`}
          change="Live Ledger"
          trend="positive"
          icon={BarChart3}
        />
        <KpiCard
          title="Conversion Rate"
          value={loading ? '...' : `${analytics?.overall_conversion_rate_pct ?? 0}%`}
          change="Live CRM"
          trend="positive"
          icon={Cpu}
        />
        <KpiCard
          title="Monthly Revenue"
          value={loading ? '...' : `$${Number(financials?.monthly_revenue_usd ?? 0).toLocaleString('en-US')}`}
          change="Tracked"
          trend="positive"
          icon={Award}
        />
        <KpiCard
          title="Estimated Valuation"
          value={loading ? '...' : `$${Number(financials?.company_valuation_usd ?? 0).toLocaleString('en-US')}`}
          change="ARR Multiple"
          trend="positive"
          icon={TrendingUp}
        />
      </section>

      <section className="grid-cols-2">
        <div className="glass-card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Top Performing Niches (Margin %)</h3>
          {marginSeries.length > 0 ? (
            <BarChart data={marginSeries} height={200} color="var(--primary)" />
          ) : (
            <p className="text-xs text-slate-400">{loading ? 'Loading...' : 'No live analytics records yet.'}</p>
          )}
        </div>

        <div className="glass-card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1rem' }}>Predicted Revenue Trajectory</h3>
          {forecastSeries.length > 0 ? (
            <LineChart data={forecastSeries} height={200} color="#6366f1" />
          ) : (
            <p className="text-xs text-slate-400">{loading ? 'Loading...' : 'No forecast records available.'}</p>
          )}
        </div>
      </section>
    </AppLayout>
  );
}
