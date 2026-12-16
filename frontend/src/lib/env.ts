// The only place the frontend reads environment values.
const configuredBaseUrl: unknown = import.meta.env.VITE_API_BASE_URL

if (typeof configuredBaseUrl !== 'string' || configuredBaseUrl.trim() === '') {
  throw new Error('VITE_API_BASE_URL is required (see frontend/.env.example).')
}

export const apiBaseUrl = configuredBaseUrl.replace(/\/$/, '')
