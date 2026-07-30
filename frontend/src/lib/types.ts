export type TestRunStatus = "passed" | "failed" | "error" | "running";

export type FailureCategory =
  | "thermal"
  | "calibration"
  | "rf_signal"
  | "firmware"
  | "power"
  | "intermittent"
  | "mechanical"
  | "unclassified";

export type RoutingAction =
  | "rerun"
  | "firmware_team"
  | "hardware_inspection"
  | "calibration_check"
  | "no_action";

export interface Device {
  id: string;
  serial_number: string;
  device_type: string;
  revision: string;
}

export interface TestSuite {
  id: string;
  name: string;
  description: string;
}

export interface TestRunListItem {
  id: string;
  device_serial: string;
  suite_name: string;
  status: TestRunStatus;
  started_at: string;
  completed_at: string | null;
  failed_step_count: number;
}

export interface TestRunSummary {
  total_runs: number;
  passed: number;
  failed: number;
  pass_rate: number | null;
}

export interface FailureRecord {
  id: string;
  ai_summary: string;
  routing_action: RoutingAction;
  reviewed_by: string | null;
  reviewed_at: string | null;
  override_category: string;
  created_at: string;
}

export interface TestStep {
  id: string;
  name: string;
  sequence: number;
  passed: boolean;
  expected_value: number | null;
  measured_value: number | null;
  unit: string;
  log_excerpt: string;
  failure_category: FailureCategory;
  classification_confidence: number | null;
  failure_record: FailureRecord | null;
}

export interface TestRunDetail {
  id: string;
  device: Device;
  suite: TestSuite;
  campaign: string | null;
  status: TestRunStatus;
  started_at: string;
  completed_at: string | null;
  operator: string | null;
  steps: TestStep[];
}

export interface NLQueryResponse {
  understood: boolean;
  message?: string;
  parsed_filter?: Record<string, string>;
  results?: TestRunListItem[];
}
