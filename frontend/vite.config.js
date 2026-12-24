import { defineConfig } from 'vite'

export default defineConfig({
    server: {
        port: 5173,
        allowedHosts: ["untagged-hardiness-fiftieth.ngrok-free.dev"],
        proxy: {
            '/student': 'http://127.0.0.1:8000',
            '/faculty': 'http://127.0.0.1:8000',
            '/projects': 'http://127.0.0.1:8000',
            '/apps': 'http://127.0.0.1:8000',
            '/health': 'http://127.0.0.1:8000'
        }
    }
})