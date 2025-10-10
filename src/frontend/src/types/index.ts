export type Role = "admin" | "gestor" | "komisia" | "uchadzac";

export interface User {
  id: string;
  email: string;
  name: string;
  role: Role;
  isActive: boolean;
  lastLogin?: Date;
  twoFactorEnabled?: boolean;
  mustChangePassword?: boolean;
  sessions?: UserSession[];
}

export interface UserSession {
  id: string;
  device: string;
  location: string;
  lastActivity: Date;
  isCurrent: boolean;
}

export interface VKHeader {
  id: string;
  title: string;
  subtitle?: string;
  organization: string;
  position: string;
  location: string;
  startDate: Date;
  endDate: Date;
  applicationDeadline: Date;
  testDate: Date;
  status: "draft" | "active" | "completed" | "cancelled";
  isEditable: boolean;
}

export interface Test {
  id: string;
  title: string;
  description: string;
  type: "multiple_choice" | "essay" | "practical" | "mixed";
  duration: number; // minutes
  questions: Question[];
  isApproved: boolean;
  createdBy: string;
  createdAt: Date;
  approvedBy?: string;
  approvedAt?: Date;
}

export interface Question {
  id: string;
  text: string;
  type: "multiple_choice" | "essay" | "practical";
  options?: string[];
  correctAnswer?: string | string[];
  points: number;
  order: number;
}

export interface VKAssignment {
  id: string;
  vkId: string;
  testId: string;
  candidateId: string;
  assignedAt: Date;
  startedAt?: Date;
  completedAt?: Date;
  status: "assigned" | "in_progress" | "completed" | "expired";
  score?: number;
  maxScore?: number;
}

export interface Candidate {
  id: string;
  name: string;
  email: string;
  phone?: string;
  applicationDate: Date;
  status:
    | "applied"
    | "test_assigned"
    | "test_completed"
    | "evaluated"
    | "rejected"
    | "accepted";
  files: CandidateFile[];
  testResults?: TestResult[];
}

export interface CandidateFile {
  id: string;
  name: string;
  type: string;
  size: number;
  uploadedAt: Date;
  url: string;
}

export interface TestResult {
  id: string;
  testId: string;
  candidateId: string;
  score: number;
  maxScore: number;
  completedAt: Date;
  answers: Answer[];
}

export interface Answer {
  questionId: string;
  answer: string | string[];
  isCorrect?: boolean;
  points?: number;
}

export interface RunStatus {
  id: string;
  vkId: string;
  status: "scheduled" | "running" | "paused" | "completed" | "cancelled";
  startTime?: Date;
  endTime?: Date;
  participants: number;
  completed: number;
  averageScore?: number;
}

export interface EvaluationConfig {
  id: string;
  vkId: string;
  members: EvaluationMember[];
  criteria: EvaluationCriteria[];
  discrepancyThreshold: number;
  isActive: boolean;
}

export interface EvaluationMember {
  id: string;
  name: string;
  email: string;
  role: string;
  isActive: boolean;
}

export interface EvaluationCriteria {
  id: string;
  name: string;
  weight: number;
  maxScore: number;
  description?: string;
}

export interface MemberScore {
  id: string;
  memberId: string;
  candidateId: string;
  criteriaId: string;
  score: number;
  comments?: string;
  submittedAt: Date;
}

export interface Aggregates {
  candidateId: string;
  totalScore: number;
  maxScore: number;
  averageScore: number;
  memberCount: number;
  discrepancies: Discrepancy[];
}

export interface Discrepancy {
  criteriaId: string;
  scores: number[];
  average: number;
  standardDeviation: number;
  isSignificant: boolean;
}

export interface DocumentsPreview {
  summary: string;
  final: string;
  minutes: string;
}

export interface AppState {
  user: {
    id: string;
    email: string;
    name: string;
    isActive: boolean;
    lastLogin: Date;
    twoFactorEnabled: boolean;
    mustChangePassword: boolean;
    sessions: Array<{
      id: string;
      device: string;
      location: string;
      lastActivity: Date;
      isCurrent: boolean;
    }>;
  } | null;
  selectedVK: VKHeader | null;
  availableVKs: VKHeader[];
  isLoading: boolean;
  error: string | null;
  login: (
    email: string,
    password: string,
    mfaCode?: string,
  ) => Promise<{ success: boolean; requiresMfa?: boolean }>;
  logout: () => void;
  selectVK: (vk: VKHeader) => void;
  updateUser: (user: {
    id: string;
    email: string;
    name: string;
    isActive: boolean;
    lastLogin: Date;
    twoFactorEnabled: boolean;
    mustChangePassword: boolean;
    sessions: Array<{
      id: string;
      device: string;
      location: string;
      lastActivity: Date;
      isCurrent: boolean;
    }>;
  }) => void;
  updateVK: (vk: VKHeader) => void;
}

export interface LoginForm {
  email: string;
  password: string;
}

export interface TwoFactorForm {
  code: string;
  rememberDevice?: boolean;
}

export interface VKForm {
  title: string;
  subtitle?: string;
  organization: string;
  position: string;
  location: string;
  startDate: Date;
  endDate: Date;
  applicationDeadline: Date;
  testDate: Date;
}

export interface TestForm {
  title: string;
  description: string;
  type: "multiple_choice" | "essay" | "practical" | "mixed";
  duration: number;
  questions: QuestionForm[];
}

export interface QuestionForm {
  text: string;
  type: "multiple_choice" | "essay" | "practical";
  options?: string[];
  correctAnswer?: string | string[];
  points: number;
}

export interface ApiResponse<T> {
  data: T;
  success: boolean;
  message?: string;
  error?: string;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  limit: number;
  hasMore: boolean;
}

export interface NavItem {
  label: string;
  path: string;
  icon: string;
  roles: Role[];
  children?: NavItem[];
}

export interface ThemeConfig {
  mode: "light" | "dark";
  primaryColor: string;
  secondaryColor: string;
}

export interface Notification {
  id: string;
  type: "info" | "success" | "warning" | "error";
  title: string;
  message: string;
  timestamp: Date;
  isRead: boolean;
}

export interface AuditLog {
  id: string;
  userId: string;
  action: string;
  resource: string;
  resourceId: string;
  timestamp: Date;
  details?: Record<string, unknown>;
}
