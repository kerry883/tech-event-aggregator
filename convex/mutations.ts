import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

export const insertEvent = mutation({
  args: {
    event: v.object({
      title: v.string(),
      description: v.optional(v.string()),
      startDate: v.string(),
      endDate: v.optional(v.string()),
      location: v.optional(v.string()),
      city: v.optional(v.string()),
      country: v.optional(v.string()),
      eventType: v.string(),
      url: v.string(),
      source: v.string(),
      sourceEventId: v.optional(v.string()),
      imageUrl: v.optional(v.string()),
      registrationUrl: v.optional(v.string()),
      isOnline: v.optional(v.boolean()),
      isFree: v.optional(v.boolean()),
      prize: v.optional(v.string()),
      organizer: v.optional(v.string()),
      tags: v.optional(v.array(v.string())),
      latitude: v.optional(v.number()),
      longitude: v.optional(v.number()),
      isActive: v.boolean(),
    }),
  },
  handler: async (ctx, { event }) => {
    // Check if event already exists (by source + sourceEventId or exact title match)
    if (event.source && event.sourceEventId) {
      const existing = await ctx.db
        .query("events")
        .filter(
          (q) =>
            q.and(
              q.eq(q.field("source"), event.source),
              q.eq(q.field("sourceEventId"), event.sourceEventId)
            )
        )
        .first();

      if (existing) {
        return existing._id;
      }
    }

    const now = Date.now();
    const eventId = await ctx.db.insert("events", {
      ...event,
      createdAt: now,
      updatedAt: now,
    });

    return eventId;
  },
});

export const logScraperRun = mutation({
  args: {
    log: v.object({
      source: v.string(),
      runId: v.string(),
      status: v.string(),
      eventsFound: v.number(),
      eventsSaved: v.number(),
      duplicatesFound: v.number(),
      executionTime: v.number(),
      startedAt: v.number(),
      completedAt: v.optional(v.number()),
      errorMessage: v.optional(v.string()),
    }),
  },
  handler: async (ctx, { log }) => {
    return await ctx.db.insert("scraperLogs", log);
  },
});

export const getAllEvents = query({
  args: {
    source: v.optional(v.string()),
    eventType: v.optional(v.string()),
    limit: v.optional(v.number()),
    offset: v.optional(v.number()),
  },
  handler: async (ctx, { source, eventType, limit = 100, offset = 0 }) => {
    let q = ctx.db.query("events").filter((q) => q.eq(q.field("isActive"), true));

    if (source) {
      q = q.filter((q) => q.eq(q.field("source"), source));
    }

    if (eventType) {
      q = q.filter((q) => q.eq(q.field("eventType"), eventType));
    }

    const total = await q.collect();
    const results = total
      .sort((a, b) => new Date(a.startDate).getTime() - new Date(b.startDate).getTime())
      .slice(offset, offset + limit);

    return {
      events: results,
      total: total.length,
      offset,
      limit,
    };
  },
});

export const getEventCount = query({
  args: {},
  handler: async (ctx) => {
    const events = await ctx.db
      .query("events")
      .filter((q) => q.eq(q.field("isActive"), true))
      .collect();

    const bySource: Record<string, number> = {};
    const byType: Record<string, number> = {};

    for (const event of events) {
      bySource[event.source] = (bySource[event.source] || 0) + 1;
      byType[event.eventType] = (byType[event.eventType] || 0) + 1;
    }

    return {
      total: events.length,
      bySource,
      byType,
    };
  },
});

export const getScraperLogs = query({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, { limit = 20 }) => {
    const logs = await ctx.db
      .query("scraperLogs")
      .order("desc")
      .take(limit);

    return logs;
  },
});

export const searchEvents = query({
  args: {
    query: v.string(),
    limit: v.optional(v.number()),
  },
  handler: async (ctx, { query: searchQuery, limit = 20 }) => {
    const allEvents = await ctx.db
      .query("events")
      .filter((q) => q.eq(q.field("isActive"), true))
      .collect();

    const searchLower = searchQuery.toLowerCase();

    const results = allEvents
      .filter(
        (e) =>
          e.title.toLowerCase().includes(searchLower) ||
          e.description?.toLowerCase().includes(searchLower) ||
          e.tags?.some((t) => t.toLowerCase().includes(searchLower))
      )
      .slice(0, limit);

    return results;
  },
});

export const deleteAllEvents = mutation({
  args: {},
  handler: async (ctx) => {
    const events = await ctx.db.query("events").collect();
    for (const event of events) {
      await ctx.db.delete(event._id);
    }
    return { deleted: events.length };
  },
});
