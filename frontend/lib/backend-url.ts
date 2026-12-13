const localBackend = process.env.NODE_ENV === 'development' ? 'http://127.0.0.1:5000' : ''

export const backendBaseUrl = (process.env.NEXT_PUBLIC_BACKEND_URL ?? localBackend).replace(/\/+$/, '')
