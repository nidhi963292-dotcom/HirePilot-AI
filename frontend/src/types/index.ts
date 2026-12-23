// Types for HirePilot AI

// ---- Core Entities ----

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  created_at: string;
  updated_at?: string;
}

export interface CandidateProfile {
  id: string;
  user_id: string;
  skills: (Skill | string)[];
  education: EducationItem[];
  experience: ExperienceItem[];
  projects: ProjectItem[];
  summary: string;
  location?: string;
  preferred_role?: string;
  job_type_preference?: string;
  raw_extracted?: Record<string, unknown>;
  resume_filename?: string;
  profile_complete: boolean;
  updated_at: string;
}

export interface Skill {
  name: string;
  level?: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  years?: number;
}

export interface EducationItem {
  institution: string;
  degree: string;
  field?: string;
  start_year?: number;
  end_year?: number;
  gpa?: number;
}

export interface ExperienceItem {
  company: string;
  title: string;
  start_date?: string;
  end_date?: string;
  current?: boolean;
  description?: string;
  skills_used?: string[];
}

export interface ProjectItem {
  name: string;
  description?: string;
  url?: string;
  technologies?: string[];
}

export interface Job {
  id: string;
  external_id: string;
  title: string;
  company: string;
  description: string;
  location?: string;
  employment_type?: string;
  required_skills?: string[];
  experience_required?: string;
  salary_range?: string;
  application_url?: string;
  posted_at?: string;
  source?: string;
  is_demo?: boolean;
  created_at: string;
  match_score?: number;
  match_explanation?: string;
}

export interface SavedJob {
  id: string;
  user_id: string;
  job_id: string;
  job: Job;
  status: 'saved' | 'applied' | 'interviewing' | 'rejected' | 'offer';
  notes?: string;
  saved_at: string;
}

export interface ChatMessage {
  id?: string;
  role: 'user' | 'assistant' | 'system' | 'tool';
  content: string;
  timestamp?: string;
  tool_calls?: ToolCall[];
  tool_results?: ToolResult[];
}

export interface ToolCall {
  id: string;
  name: string;
  arguments: Record<string, unknown>;
}

export interface ToolResult {
  tool_call_id: string;
  result: unknown;
  error?: string;
}

export interface UserPreferences {
  id: string;
  user_id: string;
  preferred_location?: string;
  job_type?: string;
  desired_roles?: string[];
  career_interests?: string[];
  updated_at: string;
}

export interface AgentActivity {
  id: string;
  action: string;
  description: string;
  timestamp: string;
  status: 'success' | 'pending' | 'failed';
}

// ---- API Response Types ----

export interface ApiResponse<T> {
  data: T;
  message?: string;
  success: boolean;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface DashboardStats {
  total_jobs: number;
  recommended: number;
  saved_jobs: number;
  searches_today: number;
  profile_completion: number;
}

export interface SkillMatch {
  skill: string;
  match: number;
}

export interface RecommendationResponse {
  jobs: Job[];
  total: number;
}
