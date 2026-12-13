// Single place that knows how the admin token is stored.
// sessionStorage (not localStorage) so the token does not outlive the tab/session.
const KEY = "admin_token"

export const getAdminToken = (): string | null =>
  typeof window === "undefined" ? null : window.sessionStorage.getItem(KEY)

export const setAdminToken = (token: string): void => {
  window.sessionStorage.setItem(KEY, token)
}

export const clearAdminToken = (): void => {
  window.sessionStorage.removeItem(KEY)
}
