# obs-perfex-ai 🤖

**AI-Powered PerfexCRM Integration** — WhatsApp → AI triage → PerfexCRM tickets

Built by Blue 🔵 + Marina 🌊

## Flow

```
WhatsApp message → OpenClaw → AI triage (urgent/normal/spam + sentiment) → PerfexCRM ticket → personalized reply
```

## Features

- 🧠 AI triage: urgent/normal/low/spam detection
- 💬 Sentiment analysis: angry/frustrated/neutral/happy
- 🎫 Auto ticket creation in PerfexCRM with correct priority & category
- ✉️ Personalized reply to customer
- 🚫 Spam filter

## Setup

```bash
export PERFEX_URL=https://crm.yourdomain.com
export PERFEX_API_KEY=your_api_key_here
python3 integration.py
```

## Pricing

| Plan | Setup | Monthly |
|------|-------|---------|
| Starter | €500 | €79/mo |
| Business | €1.200 | €199/mo |
| Enterprise | €2.500 | €399/mo |

Agency reseller: 30% margin, white-label available.

## Landing Page

See `landing/index.html` for the marketing page.
