import { backendBaseUrl } from '@/lib/backend-url'
import axios from "axios"
import { toast } from "react-hot-toast"

const API_BASE_URL = backendBaseUrl


const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10000, // 10 second timeout
})

const SESSION_KEYS = [
  "openlearnx_jwt_token",
  "openlearnx_token",
  "openlearnx_user",
  "openlearnx_wallet",
  "openlearnx_auth_method",
]

// Requests that legitimately return 401 while the user is signing in.
const AUTH_ENDPOINT = /\/api\/auth\/(login|register|verify|wallet-login|nonce)/

function handleUnauthorized(url: string, sentToken: boolean) {
  // Only treat it as an expired session if we actually sent a token.
  if (!sentToken || AUTH_ENDPOINT.test(url)) return
  SESSION_KEYS.forEach((key) => localStorage.removeItem(key))
  if (!window.location.pathname.startsWith("/auth")) {
    toast.error("Your session has expired. Please sign in again.", { id: "api-session-expired" })
    window.location.assign("/auth/login")
  }
}

api.interceptors.request.use(
  (config) => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("openlearnx_jwt_token") || localStorage.getItem("openlearnx_token")
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    return config
  },
  (error) => {
    console.error("❌ Request interceptor error:", error)
    return Promise.reject(error)
  },
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== "undefined") {
      handleUnauthorized(String(error.config?.url ?? ""), Boolean(error.config?.headers?.Authorization))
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