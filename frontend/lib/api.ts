import axios from "axios"

const API_BASE_URL = (process.env.NEXT_PUBLIC_BACKEND_URL || "http://127.0.0.1:5000").replace(/\/+$/, "")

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
      window.localStorage.setItem(TOKEN_KEY, legacyToken)
      window.localStorage.removeItem(LEGACY_TOKEN_KEY)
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

let redirectingToLogin = false

function handleUnauthorized(): void {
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
    if (error.response?.status === 401) {
      handleUnauthorized()
    }
    return Promise.reject(error)
  },
)

export default api
