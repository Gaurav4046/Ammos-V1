# Workspace Rules & Customizations — AMMOS Platform

## Enterprise SaaS UI & API Architecture Rule
- **No Hardcoded Demo Feel**: No dashboard or widget should feel like static hardcoded demo data.
- **API Integration Readiness**: Every widget, chart, KPI card, and table must be structured around typed API data models and custom React hooks / state managers so that connecting to live backend endpoints (`/api/v1/...`) requires zero refactoring of UI components.
- **Enterprise Aesthetic**: Maintain Stripe, Linear, Vercel, and OpenAI platform level design quality (Deep Navy `#08111F`, Luxury Gold `#D4AF37`, glassmorphism, micro-animations, structured loading skeletons).
