import axios from "axios";

export const http = axios.create({ baseURL: "/api/v1", timeout: 110000 });
let token: string | null = null;
let onExpired: (() => void) | null = null;

export function setToken(value: string | null) {
  token = value;
}
export function setExpiredHandler(handler: (() => void) | null) {
  onExpired = handler;
}

http.interceptors.request.use((config) => {
  if (token) {
    config.headers.set("Authorization", "Bearer " + token);
  }
  return config;
});
http.interceptors.response.use(
  (response) => response,
  (error) => {
    // Ignore stale responses from previous sessions.
    if (error.response?.status === 401 && token && error.config?.headers?.get?.("Authorization") === "Bearer " + token) {
      token = null;
      onExpired?.();
    }
    return Promise.reject(error);
  },
);