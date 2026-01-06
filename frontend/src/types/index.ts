/**
 * TypeScript type definitions for the Appian Assistant API
 */

export enum TaskStatus {
  PENDING = "pending",
  PROCESSING = "processing",
  AWAITING_APPROVAL = "awaiting_approval",
  APPROVED = "approved",
  REJECTED = "rejected",
  COMPLETED = "completed",
  FAILED = "failed",
}

export interface TaskSubmissionRequest {
  task_description: string;
  auto_approve?: boolean;
  dry_run?: boolean;
}

export interface TaskSubmissionResponse {
  job_id: string;
  status: TaskStatus;
  message: string;
}

export interface TaskStep {
  step_number: number;
  step_name: string;
  status: string;
  message?: string;
  timestamp?: string;
}

export interface TaskProgress {
  current_step: number;
  total_steps: number;
  steps: TaskStep[];
  percentage: number;
}

export interface TaskIntent {
  operation: string;
  object_type: string;
  object_name?: string;
  confidence: number;
  suggested_patterns: string[];
}

export interface TaskResult {
  success: boolean;
  intent?: TaskIntent;
  generated_code?: string;
  generated_xml?: string;
  deployment_message?: string;
  errors: string[];
  warnings: string[];
}

export interface TaskStatusResponse {
  job_id: string;
  status: TaskStatus;
  progress?: TaskProgress;
  result?: TaskResult;
  submitted_at: string;
  updated_at: string;
}

export interface ApprovalRequest {
  approved: boolean;
  comment?: string;
}

export interface AppianObjectSummary {
  uuid: string;
  name: string;
  object_type: string;
  description?: string;
  last_modified: string;
  dependencies_count: number;
  dependents_count: number;
}

export interface ObjectListResponse {
  objects: AppianObjectSummary[];
  total: number;
  object_type?: string;
}

export interface ArchitectureSummary {
  total_objects: number;
  objects_by_type: { [key: string]: number };
  last_updated?: string;
}
