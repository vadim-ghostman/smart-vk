export interface LoginRequest {
  email: string;
  password: string;
  mfa_code?: string;
}

export interface Token {
  access_token: string;
  user_id: string;
  roles: string[];
}

export interface PasswordChange {
  old_password: string;
  new_password: string;
}

export interface SessionResponse {
  id: string;
  user_id: string;
  expires_at: string;
  is_active: boolean;
  created_at: string;
}

export interface UserAccountResponse {
  id: string;
  email: string;
  status: string;
  created_at: string;
  updated_at: string;
  organization_id?: string;
  roles: Array<{
    id: string;
    name: string;
  }>;
  person?: {
    first_name: string;
    last_name: string;
    phone?: string;
  };
}

export interface UserAccountCreate {
  email: string;
  first_name: string;
  last_name: string;
  password: string;
  organization_id?: string;
  role_names?: string[];
}

export interface UserAccountUpdate {
  first_name?: string;
  last_name?: string;
  email?: string;
  status?: string;
  role_names?: string[];
}

export interface UserAccountBulkCreate {
  users: UserAccountCreate[];
}

export interface OrganizationResponse {
  id: string;
  name: string;
  code?: string;
  description?: string;
  created_at: string;
  updated_at: string;
}

export interface OrganizationCreate {
  name: string;
  code?: string;
  description?: string;
}

export interface OrganizationUpdate {
  name?: string;
  code?: string;
  description?: string;
}

export interface VKResponse {
  id: string;
  title: string;
  code?: string;
  header_json: Record<string, any>;
  organization_id: string;
  start_date?: string;
  end_date?: string;
  created_at: string;
  updated_at: string;
}

export interface VKWithStats extends VKResponse {
  candidate_count: number;
  test_count: number;
  active_test_count: number;
}

export interface VKCreate {
  title: string;
  code?: string;
  header_json?: Record<string, any>;
  organization_id: string;
  start_date?: string;
  end_date?: string;
}

export interface VKUpdate {
  title?: string;
  code?: string;
  header_json?: Record<string, any>;
  start_date?: string;
  end_date?: string;
}

export interface CustomHeaderField {
  name: string;
  value: string;
}

export interface TestBankResponse {
  id: string;
  subject: string;
  title: string;
  version: number;
  status: string;
  organization_id: string;
  owner_user_id: string;
  created_at: string;
  updated_at: string;
}

export interface TestBankWithQuestions extends TestBankResponse {
  questions: TestQuestionResponse[];
}

export interface TestQuestionResponse {
  id: string;
  test_bank_id: string;
  text: string;
  type: string;
  points: number;
  order: number;
  choices: TestChoiceResponse[];
}

export interface TestChoiceResponse {
  id: string;
  question_id: string;
  text: string;
  is_correct: boolean;
  order: number;
}

export interface TestBankCreate {
  subject: string;
  title: string;
  version?: number;
  status?: string;
  organization_id: string;
  owner_user_id: string;
  questions: TestQuestionCreate[];
}

export interface TestQuestionCreate {
  question_order: number;
  type: string;
  prompt: string;
  points: number;
  question_metadata?: any;
  choices: TestChoiceCreate[];
}

export interface TestChoiceCreate {
  choice_label: string;
  choice_text: string;
  is_correct: boolean;
}

export interface TestBankUpdate {
  subject?: string;
  title?: string;
  status?: string;
}

export interface VKTestAssignmentResponse {
  id: string;
  vk_id: string;
  test_bank_id: string;
  active_from: string;
  active_until: string;
  timer_seconds: number;
  passing_score?: number;
  created_at: string;
  updated_at: string;
}

export interface VKTestAssignmentCreate {
  vk_id: string;
  test_bank_id: string;
  active_from: string;
  active_until: string;
  timer_seconds: number;
  passing_score?: number;
}

export interface VKTestAssignmentUpdate {
  active_from?: string;
  active_until?: string;
  timer_seconds?: number;
  passing_score?: number;
}

export interface CandidateResponse {
  id: string;
  vk_id: string;
  person_id: string;
  registration_code: string;
  created_at: string;
  updated_at: string;
  person: {
    id: string;
    first_name: string;
    last_name: string;
    email?: string;
    phone?: string;
    date_of_birth?: string;
  };
}

export interface CandidateCreateWithPerson {
  vk_id: string;
  registration_code?: string;
  person: PersonCreate;
}

export interface PersonCreate {
  first_name: string;
  last_name: string;
  email?: string;
  phone?: string;
  date_of_birth?: string;
}

export interface CandidateBulkCreate {
  vk_id: string;
  candidates: PersonCreate[];
}

export interface CandidateTestAttemptResponse {
  id: string;
  candidate_id: string;
  vk_test_assignment_id: string;
  started_at: string;
  submitted_at?: string;
  duration_seconds?: number;
  auto_submitted: boolean;
  score?: number;
  passed?: boolean;
  created_at: string;
  updated_at: string;
}

export interface CandidateTestAttemptWithResponses
  extends CandidateTestAttemptResponse {
  responses: CandidateTestResponseResponse[];
}

export interface CandidateTestResponseResponse {
  id: string;
  attempt_id: string;
  question_id: string;
  choice_id: string;
  is_correct: boolean;
  points_awarded: number;
}

export interface CandidateTestAttemptStart {
  vk_test_assignment_id: string;
}

export interface CandidateTestAttemptSubmit {
  responses: Array<{
    question_id: string;
    choice_id: string;
  }>;
}

export interface TestSessionInfo {
  attempt_id: string;
  questions: TestQuestionPublicResponse[];
  timer_seconds: number;
  passing_score?: number;
}

export interface TestQuestionPublicResponse {
  id: string;
  text: string;
  type: string;
  points: number;
  order: number;
  choices: TestChoicePublicResponse[];
}

export interface TestChoicePublicResponse {
  id: string;
  text: string;
  order: number;
}

export interface VKEvaluationCriterionResponse {
  id: string;
  vk_id: string;
  name: string;
  description?: string;
  weight: number;
  max_score: number;
  created_at: string;
  updated_at: string;
}

export interface VKEvaluationCriterionCreate {
  vk_id: string;
  name: string;
  description?: string;
  weight: number;
  max_score: number;
}

export interface VKEvaluationCriterionUpdate {
  name?: string;
  description?: string;
  weight?: number;
  max_score?: number;
}

export interface CommissionScoreResponse {
  id: string;
  vk_id: string;
  candidate_id: string;
  criterion_id: string;
  evaluator_user_id: string;
  score: number;
  comments?: string;
  created_at: string;
  updated_at: string;
}

export interface CommissionScoreCreate {
  vk_id: string;
  candidate_id: string;
  criterion_id: string;
  score: number;
  comments?: string;
}

export interface CommissionScoreUpdate {
  score?: number;
  comments?: string;
}

export interface CandidateEvaluationSummary {
  candidate_id: string;
  candidate_name: string;
  written_score?: number;
  oral_scores: Record<string, number>;
  total_score: number;
  rank?: number;
  success_percentage?: number;
}

export interface AuditLogResponse {
  id: string;
  organization_id: string;
  user_id?: string;
  entity_type: string;
  entity_id?: string;
  action: string;
  actor_role?: string;
  data?: Record<string, any>;
  ip?: string;
  user_agent?: string;
  created_at: string;
  updated_at: string;
}

export interface AuditLogFilter {
  organization_id?: string;
  user_id?: string;
  entity_type?: string;
  entity_id?: string;
  action?: string;
  from_date?: string;
  to_date?: string;
  limit?: number;
  offset?: number;
}
