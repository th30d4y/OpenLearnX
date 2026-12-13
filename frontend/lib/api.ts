import { backendBaseUrl } from '@/lib/backend-url'
import axios from "axios"
import { toast } from "react-hot-toast"

const API_BASE_URL = backendBaseUrl

export const TOKEN_KEY = "openlearnx_jwt_token"
const LEGACY_TOKEN_KEY = "openlearnx_token"
const LOGIN_PATH = "/auth/login"
const ADMIN_LOGIN_PATH = "/admin/login"
const SESSION_KEYS = ["openlearnx_user", "openlearnx_wallet", "openlearnx_auth_method"]

export function getToken(): string | null {
  if (typeof window === "undefined") {
    return null
  }
  try {
    const token = window.localStorage.getItem(TOKEN_KEY)
    if (token) {
      return token
    }
    const legacyToken = window.localStorage.getItem(LEGACY_TOKEN_KEY)
    if (legacyToken) {
      try {
        window.localStorage.setItem(TOKEN_KEY, legacyToken)
        window.localStorage.removeItem(LEGACY_TOKEN_KEY)
      } catch {
        // Migration is best-effort; keep using the legacy token.
      }
      return legacyToken
    }
    return null
  } catch {
    return null
  }
}

export function setToken(token: string): void {
  if (typeof window === "undefined") {
    return
  }
  try {
    window.localStorage.setItem(TOKEN_KEY, token)
    window.localStorage.removeItem(LEGACY_TOKEN_KEY)
  } catch {
    // Storage may be unavailable (private mode, SSR-like contexts); ignore.
  }
}

export function clearToken(): void {
  if (typeof window === "undefined") {
    return
  }
  try {
    window.localStorage.removeItem(TOKEN_KEY)
    window.localStorage.removeItem(LEGACY_TOKEN_KEY)
  } catch {
    // Storage may be unavailable; ignore.
  }
}

export function clearSession(): void {
  clearToken()
  if (typeof window === "undefined") {
    return
  }
  try {
    for (const key of SESSION_KEYS) {
      window.localStorage.removeItem(key)
    }
  } catch {
    // Storage may be unavailable; ignore.
  }
}

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10000, // 10 second timeout
})

// Requests that legitimately return 401 while the user is signing in.
const AUTH_ENDPOINT = /\/api\/auth\/(login|register|verify|wallet-login|nonce)/

let redirectingToLogin = false

function handleUnauthorized(url: string, failedToken: string | null): void {
  // Only treat it as an expired session if we actually sent a token.
  if (!failedToken || AUTH_ENDPOINT.test(url)) {
    return
  }
  // Ignore a stale 401: another tab may have signed in since this request.
  const currentToken = getToken()
  if (currentToken && currentToken !== failedToken) {
    return
  }
  clearSession()
  if (typeof window === "undefined" || redirectingToLogin) {
    return
  }
  const pathname = window.location.pathname
  if (pathname.startsWith("/auth/")) {
    return
  }
  const target = pathname.startsWith("/admin") ? ADMIN_LOGIN_PATH : LOGIN_PATH
  if (pathname === target) {
    return
  }
  redirectingToLogin = true
  delete api.defaults.headers.common["Authorization"]
  toast.error("Your session has expired. Please sign in again.", { id: "api-session-expired" })
  try {
    window.location.replace(target)
  } catch {
    // Navigation may be blocked in some environments; the rejected
    // request still propagates to the caller.
  }
}

api.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== "undefined") {
      const authHeader = error.config?.headers?.Authorization
      const failedToken =
        typeof authHeader === "string" && authHeader.startsWith("Bearer ")
          ? authHeader.slice("Bearer ".length)
          : null
      handleUnauthorized(String(error.config?.url ?? ""), failedToken)
    }
    if (error.response?.status === 429 && typeof window !== "undefined") {
      const retryAfter = String(error.response.headers?.["retry-after"] ?? "")
      const seconds = /^\d+$/.test(retryAfter) ? Number(retryAfter) : NaN
      toast.error(
        Number.isFinite(seconds) && seconds > 0
          ? `Too many requests. Try again in ${seconds} seconds.`
          : "Too many requests. Please try again shortly.",
        { id: "api-rate-limit" },
      )
    }
    return Promise.reject(error)
  },
)

export default api
