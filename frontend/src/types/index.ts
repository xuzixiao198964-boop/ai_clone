export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T | null;
  timestamp: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  nickname: string;
  avatar: string;
  status: string;
  role: string;
  onboarding_completed: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Conversation {
  id: number;
  title: string;
  scene: string;
  is_active: boolean;
  created_at: string;
}

export interface Message {
  id: number;
  conversation_id: number;
  role: string;
  content: string;
  emotion: string;
  created_at: string;
}

export interface Memory {
  id: number;
  memory_type: string;
  content: string;
  importance: number;
  source: string;
  is_private: boolean;
  created_at: string;
}

export interface PersonalityProfile {
  id: number;
  dimensions: Record<string, unknown>;
  core_tags: string[];
  taboos: string[];
  version: number;
}

export interface PersonalityScene {
  id: number;
  scene_name: string;
  config: Record<string, unknown>;
}

export interface KnowledgePerson {
  id: number;
  name: string;
  relation_type: string;
  closeness: number;
  description: string;
}

export interface KnowledgeEvent {
  id: number;
  title: string;
  event_date: string;
  category: string;
  description: string;
  significance: number;
}

export interface KnowledgePreference {
  id: number;
  category: string;
  item: string;
  attitude: string;
  reason: string;
}

export interface KnowledgeOpinion {
  id: number;
  topic: string;
  domain: string;
  stance: string;
  arguments: string[];
  sensitivity: number;
}

export interface EmotionResult {
  emotion_type: string;
  intensity: number;
  confidence: number;
  trigger: string;
}

export interface EmotionRecord {
  id: number;
  emotion_type: string;
  intensity: number;
  confidence: number;
  trigger: string;
  created_at: string;
}

export interface ProactiveRule {
  id: number;
  rule_type: string;
  config: Record<string, unknown>;
  is_active: boolean;
}

export interface GrowthSnapshot {
  id: number;
  label: string;
  personality_data: Record<string, unknown>;
  memory_count: number;
  knowledge_count: number;
  created_at: string;
}

export interface TimeCapsule {
  id: number;
  content: string;
  capsule_type: string;
  target_person: string;
  unlock_date: string;
  is_unlocked: boolean;
  created_at: string;
}

export interface DigitalWill {
  id: number;
  action: string;
  trigger_type: string;
  trigger_days: number;
  is_active: boolean;
  legal_notice_accepted: boolean;
}

export interface Heir {
  id: number;
  name: string;
  contact: string;
  access_level: string;
  priority: number;
}

export interface DataImport {
  id: number;
  file_name: string;
  file_type: string;
  file_size: number;
  status: string;
  created_at: string;
}

export interface SystemConfig {
  id: string;
  key: string;
  value: string;
  category: string;
  label: string;
  description: string;
  is_secret: boolean;
  sort_order: number;
  updated_at: string;
}

export interface AuditLog {
  id: string;
  user_id: string | null;
  action: string;
  resource_type: string;
  resource_id: string | null;
  detail: Record<string, any> | null;
  ip_address: string | null;
  created_at: string;
}
