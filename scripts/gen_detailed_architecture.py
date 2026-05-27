#!/usr/bin/env python3
"""
Generate detailed architecture document with ERDs, flowcharts, and visual diagrams
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_heading(doc, text, level=1):
    return doc.add_heading(text, level=level)

def add_code_block(doc, code, language=""):
    p = doc.add_paragraph(code, style='List Number')
    p.style = 'Normal'
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)

def create_architecture_doc():
    doc = Document()
    
    # Title
    title = doc.add_heading('Tech Events Aggregator MVP', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle = doc.add_paragraph('Detailed Architecture with ERDs, Flowcharts & Data Models')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_format = subtitle.runs[0]
    subtitle_format.font.size = Pt(14)
    subtitle_format.italic = True
    
    doc.add_paragraph('Using: Next.js 16 + React + shadcn/UI + Convex Backend')
    
    # ==================== SECTION 1: ERD ====================
    add_heading(doc, '1. Entity Relationship Diagram (ERD)', level=1)
    
    doc.add_paragraph(
        'The following shows all core entities and their relationships. '
        'Convex uses a document-based model, so we map this to Convex collections.'
    )
    
    erd_text = """
    ┌─────────────────────────┐         ┌──────────────────────┐
    │      users              │         │    userInterests     │
    ├─────────────────────────┤         ├──────────────────────┤
    │ _id (ID)                │◄────────│ _id (ID)             │
    │ email (string)          │         │ userId (ID) [FK]     │
    │ name (string)           │         │ tags (array)         │
    │ location (string)       │         │ categories (array)   │
    │ latitude (number)       │         │ distance (number)    │
    │ longitude (number)      │         │ createdAt (timestamp)│
    │ isVerified (bool)       │         │ updatedAt (timestamp)│
    │ createdAt (timestamp)   │         └──────────────────────┘
    │ updatedAt (timestamp)   │
    └─────────────────────────┘

    ┌─────────────────────────┐         ┌──────────────────────┐
    │       events            │         │   savedEvents        │
    ├─────────────────────────┤         ├──────────────────────┤
    │ _id (ID)                │◄────────│ _id (ID)             │
    │ title (string)          │         │ userId (ID) [FK]     │
    │ description (string)    │         │ eventId (ID) [FK]    │
    │ source (string)         │         │ savedAt (timestamp)  │
    │ sourceId (string)       │         │ notes (string)       │
    │ sourceUrl (string)      │         │ reminder (bool)      │
    │ category (string)       │         │ addedToCalendar (bool)
    │ tags (array)            │         └──────────────────────┘
    │ startDate (timestamp)   │
    │ endDate (timestamp)     │         ┌──────────────────────┐
    │ location (string)       │         │  scraperLogs         │
    │ latitude (number)       │         ├──────────────────────┤
    │ longitude (number)      │         │ _id (ID)             │
    │ registrationUrl (string)│         │ source (string)      │
    │ price (number)          │         │ eventsFetched (num)  │
    │ isFree (bool)           │         │ eventsAdded (number) │
    │ isOnline (bool)         │         │ eventsDuplicate (num)│
    │ eventImage (string)     │         │ status (string)      │
    │ attendeeCount (number)  │         │ error (string)       │
    │ createdAt (timestamp)   │         │ executedAt (time)    │
    │ updatedAt (timestamp)   │         │ duration (number)    │
    │ embedding (array)       │         │ nextRun (timestamp)  │
    │ isDuplicate (bool)      │         └──────────────────────┘
    │ duplicateOf (ID)        │
    └─────────────────────────┘
    """
    
    doc.add_paragraph(erd_text, style='Normal')
    for run in doc.paragraphs[-1].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(8)
    
    # ==================== SECTION 2: Data Model Details ====================
    add_heading(doc, '2. Detailed Data Models (Convex Schema)', level=1)
    
    schema_code = """// convex/schema.ts
import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  users: defineTable({
    email: v.string(),
    name: v.string(),
    location: v.optional(v.string()),
    latitude: v.optional(v.number()),
    longitude: v.optional(v.number()),
    isVerified: v.boolean(),
    createdAt: v.number(),
    updatedAt: v.number(),
  }).index("by_email", ["email"]),

  userInterests: defineTable({
    userId: v.id("users"),
    tags: v.array(v.string()),
    categories: v.array(v.string()),
    distance: v.number(), // in km
    isOnlineOnly: v.boolean(),
    createdAt: v.number(),
    updatedAt: v.number(),
  }).index("by_userId", ["userId"]),

  events: defineTable({
    title: v.string(),
    description: v.string(),
    source: v.string(), // "devpost", "luma", "meetup", "mlh", "confs"
    sourceId: v.string(), // unique ID from source
    sourceUrl: v.string(),
    category: v.string(),
    tags: v.array(v.string()),
    startDate: v.number(), // unix timestamp
    endDate: v.number(),
    location: v.optional(v.string()),
    latitude: v.optional(v.number()),
    longitude: v.optional(v.number()),
    registrationUrl: v.string(),
    price: v.optional(v.number()), // in USD, null if free
    isFree: v.boolean(),
    isOnline: v.boolean(),
    eventImage: v.optional(v.string()), // URL
    attendeeCount: v.optional(v.number()),
    createdAt: v.number(),
    updatedAt: v.number(),
    embedding: v.optional(v.array(v.number())), // vector for similarity search
    isDuplicate: v.boolean(),
    duplicateOf: v.optional(v.id("events")),
  })
  .index("by_source_sourceId", ["source", "sourceId"])
  .index("by_startDate", ["startDate"])
  .index("by_category", ["category"]),

  savedEvents: defineTable({
    userId: v.id("users"),
    eventId: v.id("events"),
    savedAt: v.number(),
    notes: v.optional(v.string()),
    reminder: v.boolean(),
    addedToCalendar: v.boolean(),
  }).index("by_userId", ["userId"])
   .index("by_eventId", ["eventId"]),

  scraperLogs: defineTable({
    source: v.string(),
    eventsFetched: v.number(),
    eventsAdded: v.number(),
    eventsDuplicate: v.number(),
    status: v.string(), // "success", "partial", "failed"
    error: v.optional(v.string()),
    executedAt: v.number(),
    duration: v.number(), // in ms
    nextRun: v.number(),
  }).index("by_source", ["source"]),
});"""
    
    doc.add_paragraph('Convex Schema Definition:')
    add_code_block(doc, schema_code)
    
    # ==================== SECTION 3: API Queries & Mutations ====================
    add_heading(doc, '3. Convex API Layer (Queries & Mutations)', level=1)
    
    api_code = """// convex/events.ts - Queries
import { query, mutation } from "./_generated/server";
import { v } from "convex/values";

// Get personalized feed for a user
export const getPersonalizedFeed = query({
  args: {
    userId: v.id("users"),
    limit: v.number(),
    offset: v.number(),
  },
  handler: async (ctx, args) => {
    // 1. Fetch user interests
    const userInterests = await ctx.db
      .query("userInterests")
      .withIndex("by_userId", (q) => q.eq("userId", args.userId))
      .first();

    // 2. Fetch user location
    const user = await ctx.db.get(args.userId);

    // 3. Query events matching tags, date range (next 30 days), location
    const events = await ctx.db
      .query("events")
      .withIndex("by_startDate", (q) =>
        q.gte("startDate", Date.now())
          .lte("startDate", Date.now() + 30 * 24 * 60 * 60 * 1000)
      )
      .collect();

    // 4. Score & rank events
    const scored = events
      .filter((e) => !e.isDuplicate) // Skip duplicates
      .map((event) => {
        let score = 0;

        // Interest match (45%)
        const tagMatch = event.tags.filter((t) =>
          userInterests?.tags.includes(t)
        ).length;
        const interestScore =
          (tagMatch / Math.max(event.tags.length, 1)) * 0.45;

        // Proximity (25%)
        const proximityScore = calculateProximity(
          user?.latitude,
          user?.longitude,
          event.latitude,
          event.longitude,
          userInterests?.distance || 50
        ) * 0.25;

        // Urgency (20%) - closer to date = higher
        const daysUntilEvent =
          (event.startDate - Date.now()) / (1000 * 60 * 60 * 24);
        const urgencyScore = Math.max(0, 1 - daysUntilEvent / 30) * 0.20;

        // Quality (10%)
        const qualityScore = (
          (event.attendeeCount || 0) > 50 ? 1 : 0.5
        ) * 0.10;

        score = interestScore + proximityScore + urgencyScore + qualityScore;
        return { ...event, score };
      })
      .sort((a, b) => b.score - a.score)
      .slice(args.offset, args.offset + args.limit);

    return scored;
  },
});

// Search events by keyword
export const searchEvents = query({
  args: {
    query: v.string(),
    limit: v.number(),
  },
  handler: async (ctx, args) => {
    const events = await ctx.db
      .query("events")
      .collect();

    const results = events
      .filter(
        (e) =>
          !e.isDuplicate &&
          (e.title.toLowerCase().includes(args.query.toLowerCase()) ||
            e.description.toLowerCase().includes(args.query.toLowerCase()) ||
            e.tags.some((t) =>
              t.toLowerCase().includes(args.query.toLowerCase())
            ))
      )
      .slice(0, args.limit);

    return results;
  },
});

// Get event detail
export const getEventDetail = query({
  args: { eventId: v.id("events") },
  handler: async (ctx, args) => {
    const event = await ctx.db.get(args.eventId);
    if (!event) throw new Error("Event not found");

    // If this is a duplicate, fetch the original
    if (event.isDuplicate && event.duplicateOf) {
      return await ctx.db.get(event.duplicateOf);
    }
    return event;
  },
});

// ==================== MUTATIONS ====================

// Save an event
export const saveEvent = mutation({
  args: {
    userId: v.id("users"),
    eventId: v.id("events"),
    notes: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const existing = await ctx.db
      .query("savedEvents")
      .withIndex("by_userId", (q) => q.eq("userId", args.userId))
      .collect();

    const alreadySaved = existing.find((s) => s.eventId === args.eventId);
    if (alreadySaved) return alreadySaved._id;

    return await ctx.db.insert("savedEvents", {
      userId: args.userId,
      eventId: args.eventId,
      savedAt: Date.now(),
      notes: args.notes,
      reminder: false,
      addedToCalendar: false,
    });
  },
});

// Remove saved event
export const removeSavedEvent = mutation({
  args: { savedEventId: v.id("savedEvents") },
  handler: async (ctx, args) => {
    await ctx.db.delete(args.savedEventId);
  },
});

// Update user interests
export const updateUserInterests = mutation({
  args: {
    userId: v.id("users"),
    tags: v.array(v.string()),
    categories: v.array(v.string()),
    distance: v.number(),
    isOnlineOnly: v.boolean(),
  },
  handler: async (ctx, args) => {
    const existing = await ctx.db
      .query("userInterests")
      .withIndex("by_userId", (q) => q.eq("userId", args.userId))
      .first();

    if (existing) {
      await ctx.db.patch(existing._id, {
        tags: args.tags,
        categories: args.categories,
        distance: args.distance,
        isOnlineOnly: args.isOnlineOnly,
        updatedAt: Date.now(),
      });
      return existing._id;
    }

    return await ctx.db.insert("userInterests", {
      userId: args.userId,
      tags: args.tags,
      categories: args.categories,
      distance: args.distance,
      isOnlineOnly: args.isOnlineOnly,
      createdAt: Date.now(),
      updatedAt: Date.now(),
    });
  },
});

// Log scraper execution
export const logScraperRun = mutation({
  args: {
    source: v.string(),
    eventsFetched: v.number(),
    eventsAdded: v.number(),
    eventsDuplicate: v.number(),
    status: v.string(),
    error: v.optional(v.string()),
    duration: v.number(),
  },
  handler: async (ctx, args) => {
    return await ctx.db.insert("scraperLogs", {
      source: args.source,
      eventsFetched: args.eventsFetched,
      eventsAdded: args.eventsAdded,
      eventsDuplicate: args.eventsDuplicate,
      status: args.status,
      error: args.error,
      executedAt: Date.now(),
      duration: args.duration,
      nextRun: Date.now() + 6 * 60 * 60 * 1000, // 6 hours
    });
  },
});

// Helper function for proximity calculation
function calculateProximity(
  userLat: number | undefined,
  userLon: number | undefined,
  eventLat: number | undefined,
  eventLon: number | undefined,
  maxDistance: number
): number {
  if (!userLat || !userLon || !eventLat || !eventLon) return 0.5; // Neutral for online

  const distance = haversineDistance(userLat, userLon, eventLat, eventLon);
  return Math.max(0, 1 - distance / maxDistance);
}

function haversineDistance(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const R = 6371; // Earth's radius in km
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLon = ((lon2 - lon1) * Math.PI) / 180;
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos((lat1 * Math.PI) / 180) *
      Math.cos((lat2 * Math.PI) / 180) *
      Math.sin(dLon / 2) *
      Math.sin(dLon / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}"""
    
    doc.add_paragraph('Full Convex Query & Mutation Definitions:')
    add_code_block(doc, api_code)
    
    # ==================== SECTION 4: Data Flow Diagram ====================
    add_heading(doc, '4. Data Flow Diagram (Scraper → Aggregate → Personalize → Serve)', level=1)
    
    dataflow = """
    ┌─────────────────────────────────────────────────────────────────────┐
    │                         SOURCES LAYER                               │
    │  Devpost     Luma      Meetup      MLH      confs.tech     Reddit   │
    │  (RSS)    (Playwright) (API)      (JSON)   (GitHub)     (Scrape)   │
    └────────────────┬────────────────────────────────────────────────────┘
                     │ (Raw Events)
                     ▼
    ┌─────────────────────────────────────────────────────────────────────┐
    │                      SCRAPER LAYER (Node.js)                        │
    │  Fetch → Parse → Normalize → Deduplicate → Store Logs              │
    │                                                                      │
    │  Each scraper:                                                       │
    │  1. Fetches events from source                                      │
    │  2. Parses into common schema                                       │
    │  3. Checks for duplicates (Levenshtein + date proximity)            │
    │  4. Logs results to scraperLogs                                     │
    └────────────────┬────────────────────────────────────────────────────┘
                     │ (Normalized Events)
                     ▼
    ┌─────────────────────────────────────────────────────────────────────┐
    │                      CONVEX DATABASE                                 │
    │                   (Serverless Backend)                              │
    │                                                                      │
    │  ┌─────────────┐  ┌──────────────┐  ┌─────────────┐                 │
    │  │    events   │  │    users     │  │ userInterests              │
    │  │   (100+)    │  │   (auth'd)   │  │  (profiles) │                 │
    │  └─────────────┘  └──────────────┘  └─────────────┘                 │
    │                                                                      │
    │  ┌──────────────┐  ┌──────────────┐                                  │
    │  │ savedEvents  │  │ scraperLogs  │                                  │
    │  │ (bookmarks)  │  │  (metrics)   │                                  │
    │  └──────────────┘  └──────────────┘                                  │
    └────────────────┬────────────────────────────────────────────────────┘
                     │ (Queries)
                     ▼
    ┌─────────────────────────────────────────────────────────────────────┐
    │                    RANKING & PERSONALIZATION                        │
    │                                                                      │
    │  User Request → Apply Scoring Formula:                              │
    │  Score = (0.45 * interest) + (0.25 * proximity)                     │
    │        + (0.20 * urgency) + (0.10 * quality)                        │
    │                                                                      │
    │  Return sorted results based on user profile                        │
    └────────────────┬────────────────────────────────────────────────────┘
                     │ (Ranked Feed)
                     ▼
    ┌─────────────────────────────────────────────────────────────────────┐
    │                         FRONTEND LAYER                              │
    │                    (Next.js 16 + React)                             │
    │                                                                      │
    │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               │
    │  │  Home Feed   │  │  Event Map   │  │  Detail Page │               │
    │  │  (personalized)   │ (proximity)    │  (register)  │               │
    │  └──────────────┘  └──────────────┘  └──────────────┘               │
    │                                                                      │
    │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               │
    │  │  Saved/Likes │  │Search/Filter │  │  Onboarding  │               │
    │  │              │  │              │  │              │               │
    │  └──────────────┘  └──────────────┘  └──────────────┘               │
    └────────────────────────────────────────────────────────────────────┘
                     │ (User Actions)
                     ▼
    ┌─────────────────────────────────────────────────────────────────────┐
    │                     NOTIFICATIONS (Resend)                          │
    │                                                                      │
    │  Weekly Email Digest → "5 Events For You" → Open → Register        │
    └─────────────────────────────────────────────────────────────────────┘
    """
    
    doc.add_paragraph(dataflow, style='Normal')
    for run in doc.paragraphs[-1].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(8)
    
    # ==================== SECTION 5: Scraper Workflow ====================
    add_heading(doc, '5. Event Scraper Workflow', level=1)
    
    scraper_flow = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                   START: Trigger Scraper                        │
    │         (Cron every 6h OR manual via admin panel)               │
    └────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │            PHASE 1: FETCH from each source                      │
    │                                                                  │
    │  ┌─ Devpost ─┐  ┌─ Luma ────┐  ┌─ Meetup ────┐  ┌─ MLH ────┐  │
    │  │ Parse RSS │  │ Playwright│  │ GraphQL API │  │ JSON GET  │  │
    │  │ Feed      │  │ Render JS │  │ Query       │  │ Fetch     │  │
    │  └─────────────────────────────────────────────────────────────┘
    │                                                                  │
    │  Result: ~25 events per source (100+ total)                    │
    └────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │            PHASE 2: NORMALIZE to common schema                  │
    │                                                                  │
    │  For each event:                                                │
    │  - Extract: title, description, date, location, URL             │
    │  - Standardize date format (ISO 8601)                           │
    │  - Geocode location → latitude/longitude                        │
    │  - Extract tags/categories                                      │
    │  - Fetch event image                                            │
    │  - Assign: source, sourceId, sourceUrl                          │
    │                                                                  │
    │  Retry logic:                                                   │
    │  - Timeout? Retry once after 5s                                 │
    │  - Geocoding fail? Use city centroid                            │
    │  - Missing field? Use empty string/null                         │
    └────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │            PHASE 3: DEDUPLICATE existing events                 │
    │                                                                  │
    │  For each normalized event:                                     │
    │                                                                  │
    │  1. Check if (source, sourceId) exists in DB                   │
    │     YES → Skip (already have it)                                │
    │     NO  → Continue                                              │
    │                                                                  │
    │  2. Find similar events using:                                  │
    │     - Levenshtein distance on title (threshold: 0.85)           │
    │     - Date proximity (within 2 days)                            │
    │     - Location proximity (within 5 km)                          │
    │                                                                  │
    │     If match found → Mark as duplicate, link to original        │
    │     If no match → New event, insert to DB                       │
    │                                                                  │
    │  3. Update scraperLogs with counts:                             │
    │     - eventsFetched: 25                                         │
    │     - eventsAdded: 18 (new)                                     │
    │     - eventsDuplicate: 7 (already exist)                        │
    │     - status: "success"                                         │
    └────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │            PHASE 4: INDEX & EMBED (if using pgvector)           │
    │                                                                  │
    │  For each new event:                                            │
    │  - Create embedding of description via OpenAI                   │
    │  - Store in pgvector column for semantic search                 │
    │  - Index by startDate, category for fast queries                │
    └────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │            PHASE 5: LOG & REPORT                                │
    │                                                                  │
    │  Write to scraperLogs:                                          │
    │  {                                                               │
    │    source: "devpost",                                           │
    │    eventsFetched: 25,                                           │
    │    eventsAdded: 18,                                             │
    │    eventsDuplicate: 7,                                          │
    │    status: "success",                                           │
    │    executedAt: <timestamp>,                                     │
    │    duration: 4250, // ms                                        │
    │    nextRun: <6h from now>                                       │
    │  }                                                               │
    │                                                                  │
    │  Alert on Sentry if:                                            │
    │  - Duration > 10s (timeout risk)                                │
    │  - status = "failed"                                            │
    │  - eventsFetched = 0 (source might be down)                     │
    └────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │                   DONE: Ready to serve users                    │
    │         DB now has 100+ events, fed through rankings            │
    │          Users log in, see personalized feed                    │
    └─────────────────────────────────────────────────────────────────┘
    """
    
    doc.add_paragraph(scraper_flow, style='Normal')
    for run in doc.paragraphs[-1].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(7)
    
    # ==================== SECTION 6: Frontend Component Tree ====================
    add_heading(doc, '6. Frontend Component Tree (Next.js 16)', level=1)
    
    component_tree = """
    app/
    ├── layout.tsx (Root, Convex provider)
    ├── globals.css (Tailwind + design tokens)
    ├── page.tsx (Home → redirect to /events)
    │
    ├── auth/
    │   ├── signin/
    │   │   └── page.tsx (Email or Google OAuth)
    │   ├── callback/
    │   │   └── page.tsx (OAuth redirect handler)
    │   └── onboarding/
    │       └── page.tsx (Pick interests, location)
    │
    ├── events/
    │   ├── layout.tsx (Sidebar + navbar)
    │   ├── page.tsx (Personalized feed)
    │   ├── [eventId]/
    │   │   └── page.tsx (Event detail + register)
    │   ├── map/
    │   │   └── page.tsx (Mapbox with events)
    │   └── search/
    │       └── page.tsx (Search & filter results)
    │
    ├── saved/
    │   └── page.tsx (My bookmarks)
    │
    └── api/
        └── convex/
            └── [...convex].ts (Convex endpoint)

    components/
    ├── ui/ (shadcn provided)
    │   ├── button.tsx
    │   ├── card.tsx
    │   ├── input.tsx
    │   ├── dialog.tsx
    │   ├── dropdown-menu.tsx
    │   └── spinner.tsx
    │
    ├── EventCard.tsx
    │   ├ Event title, image, date, location
    │   ├ Save button (toggle)
    │   └ View detail link
    │
    ├── EventList.tsx
    │   ├ Grid of EventCards
    │   └ Infinite scroll / pagination
    │
    ├── EventFilter.tsx
    │   ├ Category checkboxes
    │   ├ Date range picker
    │   ├ Distance slider
    │   └ Free/paid toggle
    │
    ├── EventMap.tsx
    │   ├ Mapbox GL component
    │   ├ Event markers
    │   └ Geolocation button
    │
    ├── EventDetail.tsx
    │   ├ Full event info
    │   ├ Description, attendees, tags
    │   ├ Register button → external link
    │   ├ Save / Add to calendar
    │   └ Similar events carousel
    │
    ├── Navbar.tsx
    │   ├ Logo
    │   ├ Search bar (command/K to focus)
    │   ├ Filter button (modal)
    │   ├ User menu (account, saved, logout)
    │   └ Dark mode toggle
    │
    ├── Sidebar.tsx (on desktop)
    │   ├ Navigation links (Feed, Map, Search, Saved)
    │   ├ Upcoming events count
    │   └ User profile card
    │
    ├── SaveButton.tsx
    │   ├ Heart icon, toggle on click
    │   └ Toast feedback
    │
    ├── OnboardingFlow.tsx
    │   ├ Step 1: Pick 5+ tags from 30 options
    │   ├ Step 2: Enter city or use geolocation
    │   ├ Step 3: Set distance preference (10-100 km)
    │   ├ Step 4: Online only? (toggle)
    │   └ Step 5: Done → redirect to /events
    │
    └── LoadingCard.tsx (skeleton placeholder)

    hooks/
    ├── useEvents.ts (SWR query for feed)
    ├── useSearch.ts (SWR query for search)
    ├── useUserInterests.ts (SWR mutation for profile)
    ├── useSavedEvents.ts (SWR for bookmarks)
    └── useLocation.ts (geolocation hook)

    lib/
    ├── convex-client.ts (Convex client initialization)
    ├── utils.ts (distance calc, date format, etc.)
    └── constants.ts (categories, tags, etc.)
    """
    
    doc.add_paragraph(component_tree, style='Normal')
    for run in doc.paragraphs[-1].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)
    
    # ==================== SECTION 7: System Architecture Diagram ====================
    add_heading(doc, '7. Full System Architecture Diagram', level=1)
    
    sysarch = """
    ┌─────────────────────────────────────────────────────────────────────────────┐
    │                            CLIENT TIER                                      │
    │                                                                              │
    │  ┌─────────────────────┐                                                    │
    │  │   Next.js 16 App    │                                                    │
    │  │  (React Components) │                                                    │
    │  │  - Home Feed        │                                                    │
    │  │  - Event Map        │                                                    │
    │  │  - Event Detail     │                                                    │
    │  │  - Search & Filter  │                                                    │
    │  └──────────┬──────────┘                                                    │
    │             │                                                               │
    │   ┌─────────┴─────────┐                                                     │
    │   │     SWR Hooks     │  (Real-time cache + sync)                           │
    │   └─────────┬─────────┘                                                     │
    │             │                                                               │
    │   ┌─────────┴──────────────────┐                                            │
    │   │  shadcn/UI Components      │                                            │
    │   │  + Tailwind CSS v4          │                                            │
    │   │  + Design tokens            │                                            │
    │   └─────────┬──────────────────┘                                            │
    └─────────────┼────────────────────────────────────────────────────────────────┘
                  │ (HTTPS/WebSocket)
                  ▼
    ┌─────────────────────────────────────────────────────────────────────────────┐
    │                          VERCEL CDN/EDGE                                    │
    │          (Static assets, image optimization, ISR)                           │
    └─────────────┬────────────────────────────────────────────────────────────────┘
                  │
                  ▼
    ┌─────────────────────────────────────────────────────────────────────────────┐
    │                        CONVEX BACKEND TIER                                  │
    │                    (Serverless TypeScript)                                  │
    │                                                                              │
    │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────┐      │
    │  │ HTTP API Routes  │  │  Query Handlers  │  │  Mutation Handlers   │      │
    │  │                  │  │                  │  │                      │      │
    │  │ - /api/search    │  │ getPersonal      │  │ saveEvent            │      │
    │  │ - /api/events    │  │ Feed             │  │ updateInterests      │      │
    │  │ - /api/save      │  │ searchEvents     │  │ logScraperRun        │      │
    │  │                  │  │ getEventDetail   │  │ removeSavedEvent     │      │
    │  │                  │  │                  │  │                      │      │
    │  └──────────────────┘  └──────────────────┘  └──────────────────────┘      │
    │                                                                              │
    │  ┌──────────────────────────────────────────────────────────────────┐       │
    │  │              Database (PostgreSQL-compatible)                   │       │
    │  │                                                                  │       │
    │  │  - events (100+)       - users                                  │       │
    │  │  - savedEvents         - userInterests                          │       │
    │  │  - scraperLogs         - [indexes & full-text search]           │       │
    │  └──────────────────────────────────────────────────────────────────┘       │
    │                                                                              │
    └─────────────┬────────────────────────────────────────────────────────────────┘
                  │
        ┌─────────┼─────────┐
        │         │         │
        ▼         ▼         ▼
    ┌──────┐  ┌──────┐  ┌─────────────┐
    │Queue │  │Auth  │  │ File Storage│ (optional)
    │Jobs  │  │ OIDC │  │ (Vercel Blob)
    └──────┘  └──────┘  └─────────────┘

    ┌─────────────────────────────────────────────────────────────────────────────┐
    │                     EXTERNAL SERVICES TIER                                  │
    │                                                                              │
    │  ┌────────────────────────────────────────────────────────────────┐         │
    │  │              Event Sources (Scrapers run every 6h)             │         │
    │  │                                                                │         │
    │  │  Devpost (RSS) → Luma (Playwright) → Meetup (GraphQL API)    │         │
    │  │  → MLH (JSON) → confs.tech (GitHub) → [+3 more sources]      │         │
    │  │                                                                │         │
    │  │  Results: Parse → Normalize → Convex Insert/Update           │         │
    │  └────────────────────────────────────────────────────────────────┘         │
    │                                                                              │
    │  ┌────────────────────────────────────────────────────────────────┐         │
    │  │  External APIs:                                                │         │
    │  │  - OpenAI (embeddings for semantic search)                    │         │
    │  │  - Mapbox (geolocation, map rendering)                        │         │
    │  │  - Resend (email digests)                                     │         │
    │  │  - Sentry (error tracking)                                    │         │
    │  └────────────────────────────────────────────────────────────────┘         │
    │                                                                              │
    └─────────────────────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────────────────────────────────────────┐
    │                          MONITORING & OPS                                   │
    │                                                                              │
    │  Vercel Analytics → Sentry (errors) → Convex Dashboard (DB stats)           │
    │  Scraper Logs → Email alerts if failures                                    │
    │                                                                              │
    └─────────────────────────────────────────────────────────────────────────────┘
    """
    
    doc.add_paragraph(sysarch, style='Normal')
    for run in doc.paragraphs[-1].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(7)
    
    # Save document
    doc.save('/vercel/share/v0-project/public/MVP-Architecture-Detailed-ERD-Flowcharts.docx')
    print("✅ Generated: MVP-Architecture-Detailed-ERD-Flowcharts.docx")

create_architecture_doc()
