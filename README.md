# CampusVault React frontend

This Vite + React app keeps the existing charcoal, muted olive, and warm ivory visual language. It includes the project register, student registration and application views, faculty registration and project tools, admin sign-in, and a faculty registration review dashboard.

## Run locally

Start the FastAPI app on `http://127.0.0.1:8000`, then from this folder run:

```sh
npm install
npm run dev
```

Open the local URL Vite prints (normally `http://localhost:5173`). Change the proxy target in `vite.config.js` if FastAPI runs somewhere else. For WSL, the target must be reachable from the environment running Vite.

## Backend endpoint needed for the admin queue

The supplied backend has `PATCH /admin/{id}` but no route to list faculty registrations. The dashboard expects `GET /admin/faculty` to return a JSON array with `id`, `name`, `email`, `status`, `reviewed_by`, and `reviewed_at`. Until that endpoint exists, the dashboard displays the API error and cannot populate the queue. Admin decisions use the existing `PATCH /admin/{id}` route.

Tokens are held in memory and are cleared on refresh or sign out. The sample preview is read-only and never sends changes to the API.
