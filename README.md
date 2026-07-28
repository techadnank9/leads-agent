# Autonomous AI Lead Generation Agent

Metered, pay-per-lead business lead generation service: agents scrape Google Maps via Apify, score/enrich leads, and sell them over an x402-style paid API.

FastAPI backend + Next.js frontend with hackathon-ready buyer/seller economics.

## What is now wired

- Sellable lead endpoints:
  - `GET /leads`
  - `GET /leads/stream`
- x402-style payment semantics:
  - request header: `payment-signature`
  - missing payment => HTTP `402` + `payment-required: x402`
  - success => `payment-response` header
- Discovery endpoint for registration:
  - `GET /.well-known/agent.json`
- Economy endpoints:
  - `GET /metrics`
  - `GET /economy/status`
  - `POST /buyer/run`

## Required env

- `APIFY_API_TOKEN`
- `EXA_API_KEY`
- `NEVERMINED_API_KEY`
- `PRIVY_APP_ID`
- `PRIVY_APP_SECRET`

Optional:
- `NEVERMINED_VERIFY_URL`

## Run

```bash
cd leads-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Deploy publicly (needed for hackathon)

- Deploy this repo to Railway/Render/Fly using `Dockerfile`.
- Set production env vars.
- Verify:
  - `https://<your-domain>/health`
  - `https://<your-domain>/.well-known/agent.json`

## Register agent in Nevermined

1. Open Nevermined sandbox `Agents` page.
2. Click `Register Agent`.
3. Use your public endpoint and include:
   - service endpoint: `https://<your-domain>/leads`
   - stream endpoint: `https://<your-domain>/leads/stream`
4. Configure metering plan:
   - 10 leads -> 1 credit
   - 50 leads -> 3 credits
   - 100 leads -> 5 credits
5. Enable x402 permissions for the agent.

## Prove external paid transaction

```bash
./scripts/prove_paid_call.sh https://<your-domain> <payment-signature>
```

This shows:
- paid lead call response
- economy status update (spend/revenue/provider activity)
