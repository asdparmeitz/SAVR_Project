# SAVR Crypto Risk (Prototype)

Explainable crypto risk analysis with graph-based metrics and AI-generated explanations.

## What This Prototype Shows

- Graph-based token risk analysis (wallets, transfers, liquidity entities)
- Structural risk indicators:
  - whale concentration
  - liquidity concentration
  - exchange dependency
  - wallet clustering signal
- Natural-language explanations for risk profiles
- Minimal full-stack demo with Docker (`frontend`, `backend`, `neo4j`)

## Competition Demo Quickstart

### 1) Prerequisites

- Docker Desktop (or compatible Docker engine) running
- `docker compose` available
- API keys:
  - Alchemy
  - Etherscan
  - Anthropic (for explanation generation)

### 2) Configure Environment

From project root:

```bash
cp .env.example .env
```

Then fill `.env` with real values:

- `ALCHEMY_API_KEY`
- `ETHERSCAN_API_KEY`
- `ANTHROPIC_API_KEY`
- Optional: `MORALIS_API_KEY`

### 3) Run the Full Stack

```bash
docker compose up --build
```

Open:

- Frontend: `http://localhost:5173`
- Backend API docs: `http://localhost:8000/docs`
- Backend health: `http://localhost:8000/health`
- Neo4j Browser: `http://localhost:7474`

Default Neo4j auth (local demo): `neo4j / savrpassword123`

### 4) Ingest Token Data

Use one of these approaches:

- API route (recommended for demo): `POST /api/v1/admin/ingest/{token_address}`
- Script runner: `python3 scripts/run_ingestion.py all` (or specific token address)

### 5) Demo Flow for Judges

1. Start stack (`docker compose up --build`)
2. Trigger ingestion for one known token
3. Open token list in frontend
4. Open token detail:
   - risk metrics
   - graph visualization
   - AI explanation
5. Show Neo4j graph objects in Browser for transparency

## Known Prototype Limitations

- Some upstream APIs have changed plan/endpoint behavior (Etherscan V2, The Graph endpoint/schema differences).
- Liquidity-related metrics depend on successful subgraph endpoint compatibility.
- Wallet clustering has a fallback approximation when GDS projection config mismatches occur.
- This is a prototype focused on explainability and architecture, not production-grade data completeness.

## Public Release Checklist

Before making this repo public:

- [ ] Rotate all API keys used during development
- [ ] Ensure `.env` is not committed
- [ ] Keep only placeholders in `.env.example`
- [ ] Verify no secrets in commit history, logs, screenshots, or transcripts
- [ ] Confirm demo runs from clean clone with only documented steps
- [ ] Include a short architecture diagram (optional but recommended)
- [ ] Include judges-friendly demo script (2-5 minutes)

## Suggested Submission Positioning

Frame this as:

- a transparent risk intelligence prototype
- graph-first structural analysis for token ecosystems
- explainable AI layer grounded in computed graph features

This makes the project’s value clear even if some external API sources require paid tiers or endpoint updates.

