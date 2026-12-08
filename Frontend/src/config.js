// Backend base URL. Set VITE_API_URL at build time (e.g. on Render);
// falls back to the local Flask dev server.
export const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000').replace(/\/+$/, '')
