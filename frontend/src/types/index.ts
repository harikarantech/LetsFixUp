export type IssueCategory =
  | "road_infrastructure"
  | "waste_sanitation"
  | "water"
  | "public_utilities"
  | "environment"
  | "other";

export type ReportStatus =
  | "submitted"
  | "under_review"
  | "rejected"
  | "assigned"
  | "in_progress"
  | "resolved"
  | "reopened";

export type UserRole = "citizen" | "authority" | "analyst" | "admin";

export interface Membership {
  id: string;
  organization_id: string;
  role: UserRole;
  membership_status: string;
}

export interface User {
  id: string;
  full_name: string;
  email: string;
  account_status: string;
  created_at: string;
  memberships: Membership[];
}

export interface ReportMedia {
  id: string;
  object_key: string;
  media_type: string;
  checksum: string;
  signed_url?: string;
  created_at: string;
}

export interface StatusEvent {
  id: string;
  actor_id: string;
  old_status?: string | null;
  new_status: ReportStatus;
  note?: string | null;
  created_at: string;
}

export interface ResolutionEvidence {
  id: string;
  submitted_by: string;
  object_key: string;
  signed_url?: string;
  notes?: string | null;
  review_state: "pending_verification" | "verified" | "disputed";
  created_at: string;
}

export interface ReportSummary {
  id: string;
  category: IssueCategory;
  title: string;
  description: string;
  latitude: number;
  longitude: number;
  coordinates_coarsened: boolean;
  address?: string | null;
  status: ReportStatus;
  ai_processing_state: string;
  priority_score: number;
  priority_level: string;
  distance_meters?: number | null;
  created_at: string;
  updated_at: string;
}

export interface ReportDetail extends ReportSummary {
  reporter_id: string;
  organization_id?: string | null;
  service_area_id?: string | null;
  media: ReportMedia[];
  status_events: StatusEvent[];
  resolution_evidence: ResolutionEvidence[];
  scope_notice: string;
}

export interface AIJob {
  id: string;
  task_type: string;
  status: string;
  attempts: number;
  model_version: string;
  error_code?: string | null;
  created_at: string;
  completed_at?: string | null;
}

export interface AIPrediction {
  id: string;
  task_type: string;
  output: Record<string, any>;
  confidence: number;
  model_version: string;
  created_at: string;
}

export interface ReportAIResponse {
  report_id: string;
  ai_processing_state: string;
  jobs: AIJob[];
  predictions: AIPrediction[];
}

export interface DuplicateCandidate {
  id: string;
  report_id: string;
  candidate_report_id: string;
  candidate_title?: string | null;
  candidate_status?: string | null;
  score: number;
  explanation: Record<string, any>;
  review_state: "pending" | "confirmed" | "rejected";
  created_at: string;
}

export interface AnalyticsOverview {
  total_reports: number;
  open_reports: number;
  resolved_reports: number;
  avg_resolution_hours: number;
  by_category: { category: string; count: number }[];
  by_status: { status: string; count: number }[];
  daily_trend: { date: string; submitted: number; resolved: number }[];
}

export interface HotspotCell {
  cell_id: string;
  center_lat: number;
  center_lng: number;
  report_count: number;
  dominant_category: string;
  avg_priority_score: number;
  is_anomaly: boolean;
  anomaly_z_score: number;
}

export interface OfflineDraft {
  id: string;
  category: IssueCategory;
  title: string;
  description: string;
  latitude: number;
  longitude: number;
  address?: string;
  savedAt: string;
}
