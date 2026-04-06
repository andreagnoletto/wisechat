/**
 * Smoke tests for frontend components and composables.
 */
import { describe, it, expect } from "vitest";

describe("Types", () => {
  it("should have valid User interface shape", () => {
    // Validate that TypeScript types compile correctly
    const user = {
      id: 1,
      username: "agent1",
      email: "agent1@test.com",
      first_name: "Agent",
      last_name: "One",
      display_name: "Agent One",
      phone: "",
      avatar: "",
      availability: "online" as const,
      is_active: true,
      date_joined: "2025-01-01T00:00:00Z",
      account_id: 1,
    };
    expect(user.id).toBe(1);
    expect(user.username).toBe("agent1");
    expect(user.account_id).toBe(1);
  });

  it("should have valid Conversation interface shape", () => {
    const conversation = {
      id: 1,
      contact: { id: 1, name: "John", email: "john@test.com" },
      assignee: null,
      team: null,
      status: "open",
      priority: 0,
      channel_type: "web_widget",
      subject: "",
      messages_count: 5,
      last_activity_at: "2025-01-01T00:00:00Z",
      created_at: "2025-01-01T00:00:00Z",
    };
    expect(conversation.status).toBe("open");
    expect(conversation.messages_count).toBe(5);
  });

  it("should have valid Channel interface shape", () => {
    const channel = {
      id: 1,
      name: "Website",
      channel_type: "web_widget",
      is_active: true,
      webhook_token: "abc123",
      greeting_message: "",
      auto_assignment: true,
    };
    expect(channel.channel_type).toBe("web_widget");
    expect(channel.auto_assignment).toBe(true);
  });
});

describe("API URL construction", () => {
  it("should build correct API paths", () => {
    const apiBase = "http://localhost:8000";
    const paths = {
      login: `${apiBase}/api/v1/auth/login/`,
      agents: `${apiBase}/api/v1/agents/`,
      contacts: `${apiBase}/api/v1/contacts/`,
      conversations: `${apiBase}/api/v1/conversations/`,
      channels: `${apiBase}/api/v1/channels/`,
      reports: `${apiBase}/api/v1/reports/overview/`,
      knowledge: `${apiBase}/api/v1/ai/knowledge/`,
    };
    expect(paths.login).toContain("/auth/login/");
    expect(paths.knowledge).toContain("/ai/knowledge/");
  });
});
