'use client';

import React from 'react';
import { AppLayout } from '../../components/AppLayout';
import { KpiCard } from '../../components/KpiCard';
import { FileText, Sparkles, Sliders, Send } from 'lucide-react';
import { PageExplainer } from '../../components/PageExplainer';

export default function ProposalSinglePage() {
  return (
    <AppLayout title="AI Proposal Command">
      <PageExplainer
        title="AI Proposal Command"
        whatIsThisPage="Single proposal inspection and generation interface for enterprise clients."
        whenToOpen="When reviewing an individual proposal or generating tailored deal terms."
        whatActionsToPerform="Tune urgency framing, risk-aversion parameters, and client deal values."
        whenToLeave="Once proposal generated and queued for CEO approval."
      />
      <section className="grid-cols-4">
        <KpiCard title="Active Proposal" value="None Selected" change="Ready" trend="positive" icon={FileText} />
        <KpiCard title="Proposal Value" value="$0" change="Pending" trend="positive" icon={Sparkles} />
        <KpiCard title="Urgency Weight" value="0%" change="Configurable" trend="positive" icon={Sliders} />
        <KpiCard title="SLA Guarantee" value="Standard" change="Ready" trend="positive" icon={Send} />
      </section>
    </AppLayout>
  );
}
