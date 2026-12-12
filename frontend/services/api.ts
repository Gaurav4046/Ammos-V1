import axios, { AxiosInstance } from 'axios';
import { getBackendHost } from '../utils/apiHost';

function attachAuthInterceptor(instance: AxiosInstance, prefix = ''): AxiosInstance {
  instance.interceptors.request.use((config) => {
    config.baseURL = `${getBackendHost()}${prefix}`;
    if (typeof window !== 'undefined') {
      const token =
        localStorage.getItem('ammos_auth_token') ||
        sessionStorage.getItem('ammos_auth_token') ||
        localStorage.getItem('ammos_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    return config;
  });
  return instance;
}

export const apiClient = attachAuthInterceptor(
  axios.create({ headers: { 'Content-Type': 'application/json' } }),
  '/api/v1'
);

export const rootClient = attachAuthInterceptor(
  axios.create({ headers: { 'Content-Type': 'application/json' } }),
  ''
);

// 1. System Health & Unified CEO Dashboard
export const fetchHealthStatus = async () => {
  const res = await rootClient.get('/healthz');
  return res.data;
};

export const fetchWaveHealth = async (wave = 1) => {
  const res = await rootClient.get(`/healthz/wave${wave}`);
  return res.data;
};

export const fetchRepositoryHealth = async () => {
  const res = await apiClient.get('/repository/health');
  return res.data;
};

export const fetchSubscriptions = async () => {
  const res = await apiClient.get('/subscriptions');
  return res.data;
};

export const fetchCEODashboard = async () => {
  const res = await apiClient.get('/ceo/dashboard');
  return res.data;
};

export const fetchCEOAnalytics = async () => {
  const res = await apiClient.get('/ceo/analytics');
  return res.data;
};

export const fetchCEOFinancials = async () => {
  const res = await apiClient.get('/ceo/financials');
  return res.data;
};

export const fetchCEOPredictions = async () => {
  const res = await apiClient.get('/ceo/predictions');
  return res.data;
};

export const queryKnowledgeGraph = async (query: string) => {
  const res = await apiClient.post('/ceo/knowledge-graph/query', { query });
  return res.data;
};

// 1b. Pending Human Approvals (v1 Agency Approval Gate)
export const fetchPendingApprovals = async () => {
  const res = await apiClient.get('/agency/approvals/pending');
  return res.data;
};

export const decideApproval = async (approvalId: string, decision: 'APPROVED' | 'REJECTED', notes = '') => {
  const res = await apiClient.post(`/agency/approvals/${approvalId}/decide`, { decision, notes });
  return res.data;
};

// 2. Opportunity Intelligence (V1 Core + V2)
export const fetchOpportunities = async () => {
  const res = await rootClient.get('/api/v2/opportunities/');
  return res.data;
};

export const createOpportunity = async (payload: any) => {
  const res = await rootClient.post('/api/v2/opportunities/', payload);
  return res.data;
};

export const discoverOpportunitiesV1 = async (sources?: string[], limitPerSource = 10) => {
  const res = await apiClient.post('/v1-opportunity/discover', {
    sources: sources || null,
    limit_per_source: limitPerSource,
  });
  return res.data;
};

export const evaluateOpportunityV1 = async (payload: any) => {
  const res = await apiClient.post('/v1-opportunity/evaluate', payload);
  return res.data;
};

export const fetchV1ScoringWeights = async () => {
  const res = await apiClient.get('/v1-opportunity/weights');
  return res.data;
};

export const updateV1ScoringWeights = async (payload: any) => {
  const res = await apiClient.put('/v1-opportunity/weights', payload);
  return res.data;
};

// 3. Acquisition Machine & Opportunity V2
export const fetchAcquisitionDashboard = async () => {
  const res = await apiClient.get('/acquisition/dashboard');
  return res.data;
};

export const evaluateOpportunityV2 = async (payload: any) => {
  const res = await apiClient.post('/acquisition/evaluate-v2', payload);
  return res.data;
};

export const evaluateUniversalOpportunity = async (payload: {
  title: string;
  budget_usd: number;
  description?: string;
  category?: string;
  required_skills?: string[];
}) => {
  const res = await rootClient.post('/api/v2/opportunities/evaluate-universal', null, {
    params: {
      title: payload.title,
      budget_usd: payload.budget_usd,
      description: payload.description || '',
      category: payload.category || 'GENERAL',
    },
  });
  return res.data;
};

export const fetchMarketIntelligence = async () => {
  const res = await apiClient.get('/acquisition/market-intelligence');
  return res.data;
};

// 4. Requirement Intelligence
export const fetchRequirements = async () => {
  const res = await rootClient.get('/api/v3/requirements/');
  return res.data;
};

export const analyzeRequirement = async (payload: any) => {
  const res = await rootClient.post('/api/v3/requirements/analyze', payload);
  return res.data;
};

// 5. CRM & RevOps Engine
export const fetchRevenueMetrics = async () => {
  const res = await apiClient.get('/revops/metrics');
  return res.data;
};

export const fetchRevenueForecast = async () => {
  const res = await apiClient.get('/revops/forecast');
  return res.data;
};

export const fetchClients = async (status?: string) => {
  const url = status ? `/revops/clients?status=${encodeURIComponent(status)}` : '/revops/clients';
  const res = await apiClient.get(url);
  return res.data;
};

export const createClient = async (payload: any) => {
  const res = await apiClient.post('/revops/clients', payload);
  return res.data;
};

export const updateClientStatus = async (clientId: string, status: string, reason = '') => {
  const res = await apiClient.patch(`/revops/clients/${clientId}/status`, { status, reason });
  return res.data;
};

export const fetchFollowups = async () => {
  const res = await apiClient.get('/revops/followups');
  return res.data;
};

export const fetchMaintenanceContracts = async () => {
  const res = await apiClient.get('/revops/maintenance');
  return res.data;
};

export const fetchUpsellSignals = async () => {
  const res = await apiClient.get('/revops/upsell/signals');
  return res.data;
};

export const fetchTimeline = async (query = 'all') => {
  const res = await apiClient.get(`/revops/timeline/search?query=${encodeURIComponent(query)}`);
  return res.data;
};

// 6. Proposal Engine
export const fetchProposals = async () => {
  const res = await rootClient.get('/api/v4/proposals/');
  return res.data;
};

export const generateProposal = async (payload: any) => {
  const res = await rootClient.post('/api/v4/proposals/generate', payload);
  return res.data;
};

export const approveProposal = async (propId: string) => {
  const res = await rootClient.post(`/api/v4/proposals/${propId}/approve`);
  return res.data;
};

// 7. Execution Engine & V1 Multi-Agent Pipeline
export const fetchExecutions = async () => {
  const res = await rootClient.get('/api/v5/executions/');
  return res.data;
};

export const createExecution = async (payload: any) => {
  const res = await rootClient.post('/api/v5/executions/create', payload);
  return res.data;
};

export const startExecution = async (execId: string) => {
  const res = await rootClient.post(`/api/v5/executions/${execId}/start`);
  return res.data;
};

export const runV1AgentPipeline = async (payload: any) => {
  const res = await apiClient.post('/agents/pipeline/run', payload);
  return res.data;
};

export const fetchRegisteredAgents = async () => {
  const res = await apiClient.get('/agents/registry');
  return res.data;
};

// 8. Marketplace & Lead Acquisition
export const fetchMarketplaceConnectors = async () => {
  const res = await rootClient.get('/api/v6/marketplace/connectors/status');
  return res.data;
};

export const runAllMarketplaceConnectors = async () => {
  const res = await rootClient.post('/api/v6/marketplace/connectors/run-all');
  return res.data;
};

// 9. Delivery Engine
export const fetchDeliveryDashboard = async () => {
  const res = await apiClient.get('/delivery/dashboard');
  return res.data;
};

export const fetchDeliveryProjects = async () => {
  const res = await apiClient.get('/delivery/projects');
  return res.data;
};

export const triggerQAAudit = async (projectId: string) => {
  const res = await apiClient.post(`/delivery/projects/${projectId}/qa-audit`);
  return res.data;
};

// 10. Capability Intelligence Engine (CIE) & AI Ops
export const fetchCapabilities = async () => {
  const res = await rootClient.get('/api/v2/capability/profiles');
  return res.data;
};

export const fetchCEOCapabilityDashboard = async () => {
  const res = await rootClient.get('/api/v2/capability/ceo-dashboard');
  return res.data;
};

export const fetchMarketIntelligenceCIE = async () => {
  const res = await rootClient.get('/api/v2/capability/market-intelligence');
  return res.data;
};

export const fetchResourcePlanCIE = async () => {
  const res = await rootClient.get('/api/v2/capability/resource-plan');
  return res.data;
};

export const evaluateLearningDecisionCIE = async (capabilityName: string) => {
  const res = await rootClient.post('/api/v2/capability/learning/evaluate', null, {
    params: { capability_name: capabilityName },
  });
  return res.data;
};

// 11. Knowledge & Asset Reuse Engine (KARE)
export const fetchKAREAssets = async (query = '') => {
  const res = await rootClient.get(`/api/v2/kare/assets?q=${encodeURIComponent(query)}`);
  return res.data;
};

export const searchKARESimilarity = async (title: string, category = 'GENERAL') => {
  const res = await rootClient.post('/api/v2/kare/similarity/search', null, {
    params: { title, category },
  });
  return res.data;
};

export const generateAutoReuseRecommendations = async (title: string, category = 'GENERAL') => {
  const res = await rootClient.post('/api/v2/kare/auto-reuse/recommend', null, {
    params: { title, category },
  });
  return res.data;
};

export const fetchCEOReuseDashboard = async () => {
  const res = await rootClient.get('/api/v2/kare/ceo-dashboard');
  return res.data;
};
