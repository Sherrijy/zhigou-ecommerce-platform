export const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8080";

export class ApiError extends Error {
  status: number;
  code?: number;

  constructor(message: string, status: number, code?: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

interface ApiEnvelope<T> {
  code: number;
  message: string;
  data: T;
}

function token() {
  return localStorage.getItem("token");
}

export function authHeaders(): HeadersInit {
  const saved = token();
  return saved ? { Authorization: `Bearer ${saved}` } : {};
}

function buildUrl(path: string, baseUrl = API_BASE) {
  const base = baseUrl.replace(/\/$/, "");
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${base}${normalizedPath}`;
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers: HeadersInit = {
    ...authHeaders(),
    ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
    ...options.headers,
  };

  const response = await fetch(buildUrl(path), {
    ...options,
    headers,
  });

  let payload: ApiEnvelope<T> | null = null;
  try {
    payload = (await response.json()) as ApiEnvelope<T>;
  } catch {
    payload = null;
  }

  if (!response.ok) {
    throw new ApiError(payload?.message || `请求失败：${response.status}`, response.status, payload?.code);
  }

  if (payload && typeof payload.code === "number") {
    if (payload.code !== 0) {
      throw new ApiError(payload.message || "操作失败", response.status, payload.code);
    }
    return payload.data;
  }

  return payload as T;
}

export async function rawRequest<T>(path: string, options: RequestInit = {}, baseUrl = API_BASE): Promise<T> {
  const headers: HeadersInit = {
    ...authHeaders(),
    ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
    ...options.headers,
  };

  const response = await fetch(buildUrl(path, baseUrl), {
    ...options,
    headers,
  });

  if (!response.ok) {
    throw new ApiError(`请求失败：${response.status}`, response.status);
  }

  return (await response.json()) as T;
}

export function apiUrl(path: string, baseUrl = API_BASE) {
  return buildUrl(path, baseUrl);
}
