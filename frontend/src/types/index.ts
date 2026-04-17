export interface Target {
  id: number;
  name: string;
  base_url: string;
  scope_rules: string[];
  rate_limit: number;
  auth_mode: string;
  allowed_write_paths: string[];
  created_at?: string;
}

export interface Scan {
  id: number;
  target_id: number;
  profile: "Recon" | "Safe Deep" | "Authenticated Deep";
  status: string;
  artifact_path?: string | null;
  report_html_path?: string | null;
  report_pdf_path?: string | null;
  current_phase: string;
  progress: number;
  stats_json: Record<string, unknown>;
  error_message?: string | null;
  locale: string;
  used_session: boolean;
  created_at?: string;
  started_at?: string | null;
  finished_at?: string | null;
}

export interface Finding {
  id: number;
  scan_id: number;
  category: string;
  severity: string;
  title: string;
  endpoint: string;
  evidence: Record<string, unknown>;
  remediation: string;
  impact: string;
  retest: string;
  tags: { framework: string; id: string }[];
  false_positive: boolean;
}
