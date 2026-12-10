import axios from "axios";
import { useAuthStore } from "../store/useAuthStore";
import {
  AnalyticsOverview,
  DuplicateCandidate,
  HotspotCell,
  IssueCategory,
  ReportAIResponse,
  ReportDetail,
  ReportStatus,
  ReportSummary,
  User,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1";
export const BACKEND_ROOT = API_BASE.replace(/\/api\/v1$/, "");

export const api = axios.create({
  baseURL: API_BASE,
  timeout: 15000,
});

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().clearSession();
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  register: (data: { full_name: string; email: string; password: string }) =>
    api.post("/auth/register", data).then((r) => r.data),
  login: (data: { email: string; password: string }) =>
    api.post("/auth/login", data).then((r) => r.data),
  me: () => api.get<User>("/auth/me").then((r) => r.data),
};

export const reportsApi = {
  create: (
    data: {
      category: IssueCategory;
      title: string;
      description: string;
      latitude: number;
      longitude: number;
      address?: string;
      consent_granted: boolean;
    },
    idempotencyKey?: string
  ) =>
    api
      .post<ReportDetail>("/reports", data, {
        headers: idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {},
      })
      .then((r) => r.data),

  uploadMedia: (reportId: string, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return api
      .post(`/reports/${reportId}/media`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data);
  },

  list: (params?: { category?: string; status?: string; mine_only?: boolean; page?: number }) =>
    api
      .get<{ items: ReportSummary[]; total: number; page: number; page_size: number }>("/reports", {
        params,
      })
      .then((r) => r.data),

  getById: (id: string) => api.get<ReportDetail>(`/reports/${id}`).then((r) => r.data),

  delete: (id: string) => api.delete(`/reports/${id}`).then((r) => r.data),

  getAI: (id: string) => api.get<ReportAIResponse>(`/reports/${id}/ai`).then((r) => r.data),

  getDuplicates: (id: string) =>
    api.get<DuplicateCandidate[]>(`/reports/${id}/duplicates`).then((r) => r.data),

  reviewDuplicate: (id: string, candidateId: string, decision: "confirmed" | "rejected") =>
    api
      .post<DuplicateCandidate>(`/reports/${id}/duplicate-review`, {
        candidate_id: candidateId,
        decision,
      })
      .then((r) => r.data),

  updateStatus: (id: string, newStatus: ReportStatus, note: string) =>
    api
      .patch<ReportDetail>(`/reports/${id}/status`, { new_status: newStatus, note })
      .then((r) => r.data),

  assign: (id: string, departmentId: string, notes?: string) =>
    api
      .post(`/reports/${id}/assignments`, { department_id: departmentId, notes })
      .then((r) => r.data),

  addResolutionEvidence: (id: string, objectKey: string, notes?: string) =>
    api
      .post<ReportDetail>(`/reports/${id}/resolution-evidence`, { object_key: objectKey, notes })
      .then((r) => r.data),

  verifyResolution: (id: string, outcome: "verified" | "disputed", note?: string) =>
    api
      .post<ReportDetail>(`/reports/${id}/verification`, { outcome, note })
      .then((r) => r.data),

  nearby: (lat: number, lng: number, radiusMeters = 2000) =>
    api
      .get<ReportSummary[]>("/geo/nearby", {
        params: { lat, lng, radius_meters: radiusMeters },
      })
      .then((r) => r.data),
};

export const analyticsApi = {
  overview: () => api.get<AnalyticsOverview>("/analytics/overview").then((r) => r.data),
  hotspots: () => api.get<HotspotCell[]>("/analytics/hotspots").then((r) => r.data),
  auditLogs: () => api.get("/admin/audit-logs").then((r) => r.data),
  organizations: () => api.get("/organizations").then((r) => r.data),
  users: () => api.get<User[]>("/admin/users").then((r) => r.data),
  purgeOldReports: (olderThanDays = 0) =>
    api.post("/admin/purge-old-reports", null, { params: { older_than_days: olderThanDays } }).then((r) => r.data),
};

export const notificationsApi = {
  list: () => api.get("/notifications").then((r) => r.data),
  markRead: (id: string) => api.patch(`/notifications/${id}/read`).then((r) => r.data),
};
