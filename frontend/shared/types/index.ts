// ── Auth ──────────────────────────────────────────────────────────────────
export interface TokenPair {
  access: string;
  refresh: string;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export interface RegisterPayload {
  username: string;
  email: string;
  password: string;
  display_name?: string;
}

// ── User / Agent ─────────────────────────────────────────────────────────
export interface User {
  id: number;
  username: string;
  email: string;
  display_name: string;
  avatar: string | null;
  phone: string;
  availability: "online" | "offline" | "busy";
  is_staff: boolean;
  account_id: number | null;
}

export interface Team {
  id: number;
  name: string;
  description: string;
  member_count: number;
  created_at: string;
}

export interface TeamMember {
  id: number;
  user: User;
  team: number;
  joined_at: string;
}

// ── Account ──────────────────────────────────────────────────────────────
export interface Account {
  id: number;
  name: string;
  locale: string;
  domain: string;
  created_at: string;
}

export interface AccountMembership {
  id: number;
  account: number;
  user: number;
  role: "administrator" | "agent";
  created_at: string;
}

// ── Contact ──────────────────────────────────────────────────────────────
export interface Contact {
  id: number;
  name: string;
  email: string;
  phone: string;
  avatar: string | null;
  identifier: string;
  custom_attributes: Record<string, unknown>;
  city: string;
  country: string;
  last_activity_at: string | null;
  created_at: string;
  updated_at: string;
  labels?: Label[];
}

export interface ContactListItem {
  id: number;
  name: string;
  email: string;
  phone: string;
  city: string;
  country: string;
  last_activity_at: string | null;
  created_at: string;
}

export interface ContactNote {
  id: number;
  contact: number;
  user: number;
  user_display: string;
  content: string;
  created_at: string;
}

export interface Label {
  id: number;
  title: string;
  description: string;
  color: string;
  created_at: string;
}

// ── Conversation ─────────────────────────────────────────────────────────
export type ConversationStatus = "open" | "resolved" | "pending" | "snoozed";
export type ConversationPriority = 0 | 1 | 2 | 3 | 4;
export type MessageType = 0 | 1 | 2 | 3; // incoming, outgoing, activity, template
export type ContentType = "text" | "image" | "file" | "audio" | "video" | "location" | "cards";

export interface Message {
  id: number;
  conversation: number;
  sender: number | null;
  sender_name: string | null;
  contact: number | null;
  message_type: MessageType;
  content_type: ContentType;
  content: string;
  private: boolean;
  attachments: unknown[];
  external_id: string;
  created_at: string;
}

export interface Conversation {
  id: number;
  contact: ContactListItem;
  assignee: User | null;
  team: number | null;
  status: ConversationStatus;
  priority: ConversationPriority;
  channel_type: string;
  subject: string;
  first_reply_at: string | null;
  resolved_at: string | null;
  snoozed_until: string | null;
  last_activity_at: string;
  created_at: string;
  labels: Label[];
  last_message: Message | null;
}

export interface ConversationListItem {
  id: number;
  contact_name: string;
  assignee_name: string | null;
  status: ConversationStatus;
  priority: ConversationPriority;
  channel_type: string;
  last_activity_at: string;
  created_at: string;
  last_message_preview: { content: string; created_at: string } | null;
}

export interface CannedResponse {
  id: number;
  short_code: string;
  content: string;
  created_at: string;
  updated_at: string;
}

// ── Paginated Response ───────────────────────────────────────────────────
export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

// ── Channel ──────────────────────────────────────────────────────────────
export type ChannelType = "web_widget" | "whatsapp" | "email" | "telegram" | "facebook" | "api";

export interface Channel {
  id: number;
  name: string;
  channel_type: ChannelType;
  is_active: boolean;
  webhook_token: string;
  greeting_message: string;
  auto_assignment: boolean;
  created_at: string;
  updated_at: string;
  web_widget?: WebWidgetConfig;
  whatsapp?: WhatsAppConfig;
  email_config?: EmailConfig;
  telegram?: TelegramConfig;
  facebook?: FacebookConfig;
}

export interface ChannelListItem {
  id: number;
  name: string;
  channel_type: ChannelType;
  is_active: boolean;
  auto_assignment: boolean;
  created_at: string;
}

export interface WebWidgetConfig {
  website_url: string;
  welcome_title: string;
  welcome_tagline: string;
  widget_color: string;
  reply_time: string;
  pre_chat_form_enabled: boolean;
}

export interface WhatsAppConfig {
  provider: "meta" | "waha";
  phone_number: string;
  phone_number_id: string;
  business_account_id: string;
  webhook_verify_token: string;
  waha_url: string;
  waha_session: string;
}

export interface EmailConfig {
  email: string;
  imap_host: string;
  imap_port: number;
  imap_login: string;
  imap_enable_ssl: boolean;
  smtp_host: string;
  smtp_port: number;
  smtp_login: string;
  smtp_enable_starttls: boolean;
}

export interface TelegramConfig {
  bot_username: string;
}

export interface FacebookConfig {
  page_id: string;
  app_id: string;
}

// ── Automation ───────────────────────────────────────────────────────────
export type AutomationEvent = "conversation_created" | "conversation_updated" | "message_created";

export interface AutomationCondition {
  id?: number;
  attribute: string;
  operator: string;
  value: string;
}

export interface AutomationAction {
  id?: number;
  action_type: string;
  params: Record<string, unknown>;
}

export interface AutomationRule {
  id: number;
  name: string;
  description: string;
  event_type: AutomationEvent;
  is_active: boolean;
  priority: number;
  conditions: AutomationCondition[];
  actions: AutomationAction[];
  created_at: string;
  updated_at: string;
}

export interface AutomationRuleListItem {
  id: number;
  name: string;
  event_type: AutomationEvent;
  is_active: boolean;
  priority: number;
  conditions_count: number;
  actions_count: number;
  created_at: string;
}

// ── Reports ──────────────────────────────────────────────────────────────
export interface ReportOverview {
  conversations_count: number;
  incoming_messages: number;
  outgoing_messages: number;
  first_response_time: number;
  resolution_time: number;
  resolutions_count: number;
}

export interface TimeSeriesPoint {
  date: string;
  value: number;
}

// ── AI ───────────────────────────────────────────────────────────────────
export interface KnowledgeArticle {
  id: number;
  title: string;
  content: string;
  category: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AISuggestions {
  suggestions: string[];
}

export interface AISummary {
  summary: string;
}

export interface AILabelSuggestions {
  labels: string[];
}
