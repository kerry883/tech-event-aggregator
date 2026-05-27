import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  events: defineTable({
    title: v.string(),
    description: v.optional(v.string()),
    startDate: v.string(), // ISO 8601
    endDate: v.optional(v.string()),
    location: v.optional(v.string()),
    city: v.optional(v.string()),
    country: v.optional(v.string()),
    eventType: v.string(), // "hackathon", "conference", "meetup", "workshop", etc.
    url: v.string(), // Link to original event
    source: v.string(), // "devpost", "luma", "mlh", "meetup", "confs.tech"
    sourceEventId: v.optional(v.string()), // ID from original source
    imageUrl: v.optional(v.string()),
    registrationUrl: v.optional(v.string()),
    isOnline: v.optional(v.boolean()),
    isFree: v.optional(v.boolean()),
    prize: v.optional(v.string()),
    organizer: v.optional(v.string()),
    tags: v.optional(v.array(v.string())), // ["AI", "beginner-friendly", "in-person"]
    latitude: v.optional(v.number()),
    longitude: v.optional(v.number()),
    createdAt: v.number(), // timestamp
    updatedAt: v.number(),
    isActive: v.boolean(), // soft delete flag
  })
    .index("by_source", ["source"])
    .index("by_startDate", ["startDate"])
    .index("by_type", ["eventType"])
    .index("by_isActive", ["isActive"]),

  scraperLogs: defineTable({
    source: v.string(), // "devpost", "luma", "mlh"
    runId: v.string(), // unique identifier for this run
    status: v.string(), // "running", "completed", "failed"
    eventsFound: v.number(),
    eventsSaved: v.number(),
    duplicatesFound: v.number(),
    errorMessage: v.optional(v.string()),
    executionTime: v.number(), // milliseconds
    startedAt: v.number(),
    completedAt: v.optional(v.number()),
  })
    .index("by_source", ["source"])
    .index("by_runId", ["runId"])
    .index("by_startedAt", ["startedAt"]),
});
