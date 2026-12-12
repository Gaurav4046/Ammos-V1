# AMMOS LIVE CONNECTION REQUIREMENTS REPORT
**Autonomous AI Money Machine OS (AMMOS) — Version 2.0 Credential & Connection Plan**
**Date**: August 9, 2026 | **Security Classification**: Zero Password Storage / OAuth & API Key Protocol

---

## 1. Executive Summary

This document specifies the exact, minimal external credentials required from the business owner to activate direct automated API interactions for live revenue generation. 

- 🔒 **Security Guarantee**: AMMOS **NEVER** requests, stores, or logs personal passwords, OTPs, or 2FA codes. All authentication uses official developer OAuth tokens or local environment variables.
- ⚡ **Zero-Blocker Fallback**: If an external API credential is not provided, AMMOS does not crash or stall; it automatically routes proposal submissions through copy-button-ready **Owner Action Cards** (< 30 seconds owner effort per deal).

---

## 2. External Credential Matrix for Live Revenue Activation

| # | Service Name | Why Required | What AMMOS Does Without It | Exact Owner Input Required | Where Configured | Security Method | Unlocks Capability | Required for 1st Live Revenue? | Alternative Legitimate Method |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Freelancer.com API** | Direct automated bid/proposal submission | Uses Owner Action Cards | OAuth Access Token | `backend/.env` (`FREELANCER_OAUTH_TOKEN`) | OAuth 2.0 Bearer Token | 100% Automated Bid Posting | **NO** (Action Cards active) | Owner Action Card (< 30s) |
| **2** | **Upwork GraphQL API** | Direct automated proposal submission | Uses Owner Action Cards | OAuth Client ID & Token | `backend/.env` (`UPWORK_API_KEY`, `UPWORK_OAUTH_TOKEN`) | OAuth 2.0 Token | 100% Automated Proposal Posting | **NO** (Action Cards active) | Owner Action Card (< 30s) |
| **3** | **Stripe Payment Gateway** | Automated credit card client invoicing | Generates direct client invoice links / escrow instructions | Secret Key & Webhook Secret | `backend/.env` (`STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`) | Encrypted API Key | Automated Credit Card Processing | **NO** (Direct Invoice / Escrow active) | Client Bank/Escrow Link |
| **4** | **Resend Email API** | Automated proposal email delivery to clients | Uses Telegram / Web UI Action Cards | API Key | `backend/.env` (`RESEND_API_KEY`) | HTTPS Bearer Token | Automated Email Proposal Dispatch | **NO** (Web UI / TG active) | Manual Email Copy/Paste |
| **5** | **Telegram Bot** | Real-time Level-4 CEO Approval alerts to phone | Logs approvals in Next.js UI (`/approvals`) | Bot Token & Chat ID | `backend/.env` (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) | Telegram Bot API Token | Push Alerts to Owner Phone | **NO** (Next.js UI active) | Local UI Notification |

---

## 3. Owner Action Plan (Concise 3-Step Setup)

To enable 100% automated API submissions on Freelancer.com:
1. **Step 1**: Log into [Freelancer.com Developer Portal](https://www.freelancer.com/api).
2. **Step 2**: Generate an OAuth token with `bids:write` permission.
3. **Step 3**: Add `FREELANCER_OAUTH_TOKEN=your_token_here` into `backend/.env`.

*(If you prefer not to configure API keys, no action is required — AMMOS will present pre-formatted 1-click Action Cards in your Next.js Dashboard).*
