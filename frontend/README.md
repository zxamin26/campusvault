# CampusVault React frontend

Requires Node.js 20+ and your existing FastAPI application running at http://127.0.0.1:8000.

1. Extract this folder beside your backend (not inside its Python virtual environment).
2. Open a terminal in this folder: `npm install`, then `npm run dev`.
3. Open the URL Vite prints (usually http://localhost:5173).

Vite proxies the four API prefixes to FastAPI, so no CORS changes are needed for local development. Keep your old Jinja frontend intact. If your API runs on another port, edit vite.config.js. If running in Docker/WSL, make sure the API is reachable from the environment running Vite.

Routes used: POST /student/signup, /student/login, /faculty/login, /projects/, /projects/{id}/apply; GET /projects/listprojects, /apps/me, /projects/{id}/apps; PATCH /apps/{id}. Login uses form data, other bodies use JSON. Tokens stay in memory and refresh signs you out. Faculty project filtering is a UI convenience, not authorization. Backend must enforce ownership and permissions.

If the API is offline, the error panel offers a read-only sample project register. Sample data is explicitly labelled. Login/registration still require the real backend.

`npm run build` produces dist/ for production. Vite's dev proxy is not a production reverse proxy: configure your production server to serve the React build and forward the API prefixes to FastAPI. No backend changes are included. Verify all routes against your current backend before the demo.
