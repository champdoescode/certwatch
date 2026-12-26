# CertWatch frontend

Next.js App Router UI for CertWatch. Python FastAPI remains the backend.

```text
frontend/
  app/           Next.js routes and layouts
  components/    Shared UI pieces
  lib/           API client and other helpers
  types/         JSON types that match the FastAPI payloads
  public/        Static files
```

## Run locally

From `frontend/`:

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The FastAPI app stays on `http://127.0.0.1:8000`.
