# AMMOS STEP 5A: LIVE MARKETPLACE CREDENTIAL REQUIREMENTS REPORT
**Autonomous AI Money Machine OS (AMMOS) — Version 2.0 Operational Setup**
**Date**: August 9, 2026 | **Focus**: Marketplace Credential & Integration Requirements Analysis

---

## 1. Executive Summary

This report establishes the live marketplace credential requirements for **AMMOS Step 5A**. Based on the explicit priority order (1. Upwork, 2. Freelancer, 3. Fiverr, 4. Other), **Upwork** has been evaluated and selected as the primary marketplace platform for live integration.

**Security Policy**: No credentials, secrets, API tokens, or private keys are exposed in this report or hardcoded into the source code. All external platform credentials must be configured securely in the `backend/.env` file.

---

## 2. Selected Platform Analysis: Upwork Freelance Marketplace

### 2.1 API & Credential Requirements
To enable live Upwork project discovery and proposal submission, the following OAuth 2.0 API credentials are required from the Upwork Developer Portal:

1. **Upwork API Key / Client ID**: Issued upon creating an API application on Upwork.
2. **Upwork Client Secret**: Secret token used to authenticate the API application.
3. **Upwork OAuth Access Token**: Token granted after user authorization via OAuth flow.
4. **Upwork OAuth Access Token Secret**: Access token secret for request signing.

### 2.2 Expected Environment Variable Names
The existing AMMOS configuration engine (`backend/config.py`) expects the following environment variable keys in `backend/.env`:

```env
# Upwork Marketplace API Credentials
UPWORK_API_KEY=your_upwork_api_key_here
UPWORK_CLIENT_SECRET=your_upwork_client_secret_here
UPWORK_OAUTH_TOKEN=your_upwork_oauth_token_here
UPWORK_OAUTH_SECRET=your_upwork_oauth_secret_here
```

### 2.3 Credential Configuration Location
- **Configuration File**: `backend/.env`
- **File Protection**: Listed in `.gitignore` to ensure secret keys are never committed to version control.

### 2.4 Required Permissions & OAuth Scopes
- **`job_search` / `read_opportunities`**: Grants read-only access to query live marketplace job postings, budgets, client histories, and required skills.
- **`proposals_write`**: Grants permission to draft and submit proposals on behalf of the authenticated freelancer/agency account.

---

## 3. Capability & Feature Support Breakdown

| Capability Stage | Current Code Support | Operational Mode | Live vs Mock/Fallback Status |
| :--- | :--- | :--- | :--- |
| **Live Project Discovery** | Supported | Dual Mode | **LIVE** when `UPWORK_API_KEY` present; **MOCK FALLBACK** active when key absent. |
| **Project Details Extraction** | Supported | Functional | Normalizes titles, budgets, descriptions, and skill tags into `NormalizedOpportunity`. |
| **Proposal Creation** | Supported | Functional | `ProposalService` generates client-specific proposals, deliverables, and pricing matrices. |
| **Proposal Submission** | Protected | Level-4 Gate | Held behind **Level-4 CEO Approval Gate** (`/approvals`). Prevents unauthorized external posts. |
| **Application Status Tracking** | Supported | Functional | Tracked in CRM & RevOps pipeline (`DRAFT` $\rightarrow$ `SUBMITTED` $\rightarrow$ `APPROVED` $\rightarrow$ `WON`). |

---

## 4. Verification, Policy & Terms Compliance

- **Marketplace Account Verification**: Requires an active Upwork Freelancer or Agency account with verified identity and an approved Upwork Developer API app.
- **Automation & TOS Compliance**: Upwork permits API integration for job discovery and proposal management through its official OAuth 2.0 API platform. Automated proposal posting must comply with rate limits and Upwork Terms of Service.
- **Built-In Security Gate**: AMMOS strictly enforces Level-4 CEO Approval before any proposal or application can be submitted externally to an external client.

---

## 5. Mandatory Summary Block

```
SELECTED PLATFORM:
Upwork Freelance Marketplace (upwork)

REQUIRED CREDENTIALS:
UPWORK_API_KEY, UPWORK_CLIENT_SECRET, UPWORK_OAUTH_TOKEN, UPWORK_OAUTH_SECRET

REQUIRED PERMISSIONS:
job_search (read_opportunities), proposals_write

CURRENT CONNECTOR STATUS:
IMPLEMENTED (Active with Built-In Mock Fallback Engine)

LIVE DISCOVERY SUPPORTED:
YES (Requires UPWORK_API_KEY in backend/.env; fallback active)

LIVE APPLICATION SUPPORTED:
YES (Protected behind Level-4 CEO Approval Gate; requires OAuth token)

OWNER ACTION REQUIRED:
Configure UPWORK_API_KEY, UPWORK_CLIENT_SECRET, and UPWORK_OAUTH_TOKEN in backend/.env if live Upwork API integration is desired. Otherwise, system continues to operate in 100% stable local fallback mode.
```
