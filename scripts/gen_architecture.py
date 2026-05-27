#!/usr/bin/env python3
"""Generate comprehensive architecture docs for Tech Events Aggregator MVP."""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_heading(doc, text, level=1):
    """Add a styled heading."""
    doc.add_heading(text, level=level)

def add_code_block(doc, code, language="typescript"):
    """Add a code block with monospace font."""
    p = doc.add_paragraph()
    p.style = 'Normal'
    run = p.add_run(code)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(50, 50, 50)
    # Add light gray background
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), 'F0F0F0')
    p._element.get_or_add_pPr().append(shading_elm)

def add_table(doc, rows, cols, data):
    """Add a table with data."""
    table = doc.add_table(rows=rows, cols=cols)
    table.style = 'Light Grid Accent 1'
    for i, row_data in enumerate(data):
        row = table.rows[i]
        for j, cell_data in enumerate(row_data):
            row.cells[j].text = str(cell_data)

# Create document
doc = Document()

# Title
title = doc.add_heading('Tech Events Aggregator MVP', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_paragraph('Detailed Architecture with Convex Backend + Next.js/React Frontend')
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle_format = subtitle.runs[0]
subtitle_format.font.size = Pt(14)
subtitle_format.font.italic = True

doc.add_paragraph('Version: 1.0 | Date: May 2026\n')

# ==================== PART 1: PRODUCTION MVP ====================
doc.add_page_break()
add_heading(doc, 'PART 1: PRODUCTION MVP ARCHITECTURE (Hackathon Day)', level=1)

add_heading(doc, '1. System Overview', level=2)
doc.add_paragraph(
    'The MVP is a real-time event aggregation and discovery platform that scrapes multiple event sources, '
    'deduplicates them using AI, ranks them by user interest and proximity, and delivers a personalized feed '
    'with map visualization, email digests, and save/calendar integration.'
)

doc.add_paragraph('Core Stack:')
doc.add_paragraph('• Frontend: Next.js 16 (App Router) + React 19 + shadcn/ui', style='List Bullet')
doc.add_paragraph('• Backend: Convex (serverless, real-time sync)', style='List Bullet')
doc.add_paragraph('• Database: Convex (built-in schema management)', style='List Bullet')
doc.add_paragraph('• AI/Embeddings: Vercel AI SDK + OpenAI embeddings', style='List Bullet')
doc.add_paragraph('• Vector Store: Convex vector search', style='List Bullet')
doc.add_paragraph('• Maps: Mapbox GL JS', style='List Bullet')
doc.add_paragraph('• Email: Resend', style='List Bullet')
doc.add_paragraph('• Deployment: Vercel (frontend) + Convex Cloud (backend)', style='List Bullet')

add_heading(doc, '2. Architecture Diagram (Text)', level=2)
diagram = """
┌──────────────────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js 16)                            │
│  ┌────────────┐  ┌──────────────┐  ┌─────────┐  ┌──────────────────┐   │
│  │ Onboarding │  │ Personalized  │  │  Map    │  │ Event Detail +   │   │
│  │  (tags,    │  │  Feed         │  │ View    │  │ Calendar Export  │   │
│  │ location)  │  │  (ranked by   │  │         │  │                  │   │
│  │            │  │  relevance)   │  │ (Mapbox)│  │                  │   │
│  └────────────┘  └──────────────┘  └─────────┘  └──────────────────┘   │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ React Query / SWR (real-time sync from Convex)                   │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└────────────────────────┬─────────────────────────────────────────────────┘
                         │ Convex Client
                         ▼
┌──────────────────────────────────────────────────────────────────────────┐
│           Convex Backend (Serverless, Auto-scaling)                      │
│                                                                            │
│  ┌──────────────────────┐  ┌──────────────────────┐                      │
│  │ Queries (read data)  │  │ Mutations (writes)   │                      │
│  │ • getFeed()          │  │ • saveEvent()        │                      │
│  │ • searchEvents()     │  │ • deleteEvent()      │                      │
│  │ • getEventDetail()   │  │ • updateUserProfile()                       │
│  │ • getUserInterests() │  │ • submitEventViaForm()                      │
│  └──────────────────────┘  └──────────────────────┘                      │
│                                                                            │
│  ┌────────────────────────────────────────────────────────────────┐      │
│  │ HTTP Actions (external scraper webhooks, cron callbacks)       │      │
│  │ • /scrapeDevpost, /scrapeLuma, /scrapeMLH                      │      │
│  │ • /deduplicateEvents, /rankEvents                              │      │
│  └────────────────────────────────────────────────────────────────┘      │
│                                                                            │
│  ┌────────────────────────────────────────────────────────────────┐      │
│  │ Convex DB (Type-safe schema with built-in vector search)       │      │
│  │ • events, users, savedEvents, userInterests, scraperLogs       │      │
│  └────────────────────────────────────────────────────────────────┘      │
└──────────────────────┬──────────────────┬────────────────────────────────┘
                       │                  │
        ┌──────────────┘                  └──────────────┐
        ▼                                                 ▼
┌──────────────────────┐                    ┌────────────────────────┐
│ External Scrapers    │                    │ External Services      │
│ (Node.js scripts or  │                    │ • Resend (email)       │
│  third-party)        │                    │ • OpenAI (embeddings)  │
│ • Devpost RSS        │                    │ • Mapbox (geocoding)   │
│ • MLH JSON           │                    │ • Vercel Cron (jobs)   │
│ • Luma scraper       │                    └────────────────────────┘
│ • Meetup GraphQL     │
│ • confs.tech JSON    │
└──────────────────────┘
"""
doc.add_paragraph(diagram)

add_heading(doc, '3. Convex Data Models (Schema)', level=2)
doc.add_paragraph(
    'Define all tables in convex/schema.ts. Convex uses TypeScript for zero-runtime validation:'
)

schema_code = """// convex/schema.ts
import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  users: defineTable({
    clerkId: v.string(),
    email: v.string(),
    name: v.optional(v.string()),
    location: v.optional(v.string()),       // city or full address
    latitude: v.optional(v.number()),
    longitude: v.optional(v.number()),
    interests: v.array(v.string()),         // tags: ["AI", "hackathon", "web3"]
    savedEventIds: v.array(v.id("events")),
    emailPreference: v.optional(v.string()), // "daily", "weekly", "off"
    createdAt: v.number(),
    updatedAt: v.number(),
  }).index("by_clerkId", ["clerkId"]),

  events: defineTable({
    title: v.string(),
    description: v.string(),
    imageUrl: v.optional(v.string()),
    startDate: v.number(),                  // unix timestamp
    endDate: v.number(),
    eventType: v.string(),                  // "hackathon", "conference", "meetup", "workshop"
    tags: v.array(v.string()),              // auto-generated by LLM: ["AI", "beginner"]
    location: v.string(),
    latitude: v.number(),
    longitude: v.number(),
    isOnline: v.boolean(),
    url: v.string(),                        // link to original event
    source: v.string(),                     // "devpost", "luma", "meetup", "mlh"
    sourceId: v.string(),                   // original ID on source platform
    registrationUrl: v.optional(v.string()),
    registrationDeadline: v.optional(v.number()),
    capacity: v.optional(v.number()),
    registeredCount: v.optional(v.number()),
    isFree: v.boolean(),
    priceRange: v.optional(v.string()),     // "$0-50", "$50-100", etc.
    organizer: v.string(),
    organizerVerified: v.boolean(),
    embeddings: v.array(v.number()),        // OpenAI embeddings for semantic search
    similarity_tags: v.array(v.string()),   // dedupe key
    lastSeenAt: v.number(),                 // last scrape update
    createdAt: v.number(),
    updatedAt: v.number(),
  })
    .index("by_source_id", ["source", "sourceId"])
    .index("by_date", ["startDate"])
    .index("by_type", ["eventType"])
    .vectorIndex("by_embeddings", {
      vectorField: "embeddings",
      dimensions: 1536, // OpenAI text-embedding-3-small
    }),

  savedEvents: defineTable({
    userId: v.id("users"),
    eventId: v.id("events"),
    savedAt: v.number(),
  })
    .index("by_userId", ["userId"])
    .index("by_eventId", ["eventId"]),

  userInterests: defineTable({
    userId: v.id("users"),
    tag: v.string(),
    weight: v.number(),                     // 0-1, how much user likes this tag
    lastUpdated: v.number(),
  }).index("by_userId", ["userId"]),

  scraperLogs: defineTable({
    source: v.string(),
    status: v.string(),                     // "success", "error", "partial"
    eventsAdded: v.number(),
    eventsDeduplicated: v.number(),
    error: v.optional(v.string()),
    startedAt: v.number(),
    completedAt: v.number(),
  }).index("by_source", ["source"]),
});
"""
add_code_block(doc, schema_code)

add_heading(doc, '4. API Endpoints (Convex)', level=2)
doc.add_paragraph('All endpoints are type-safe and auto-generate client hooks.')

endpoints_code = """// convex/events.ts - Query functions
export const getFeed = query({
  args: { userId: v.id("users"), limit: v.optional(v.number()) },
  handler: async (ctx, args) => {
    // 1. Get user interests and location
    const user = await ctx.db.get(args.userId);
    // 2. Get user's interest embeddings (avg)
    const interests = await ctx.db
      .query("userInterests")
      .withIndex("by_userId", (q) => q.eq("userId", args.userId))
      .collect();
    // 3. Vector search for semantically similar events
    const results = await ctx.db
      .query("events")
      .withSearchIndex("by_embeddings", (q) => q.search("embeddings", userEmbedding))
      .take(args.limit || 20);
    // 4. Re-rank by proximity (PostGIS-like logic in code)
    const ranked = results
      .map(event => ({
        ...event,
        score: scoreEvent(event, user, interests),
      }))
      .sort((a, b) => b.score - a.score);
    return ranked;
  },
});

export const searchEvents = query({
  args: { query: v.string(), userId: v.id("users") },
  handler: async (ctx, args) => {
    // Full-text + vector search
    const results = await ctx.db
      .query("events")
      .filter((q) => q.search("title", args.query))
      .take(10);
    return results;
  },
});

export const getEventDetail = query({
  args: { eventId: v.id("events") },
  handler: async (ctx, args) => {
    return await ctx.db.get(args.eventId);
  },
});

// convex/users.ts - Mutation functions
export const saveEvent = mutation({
  args: { userId: v.id("users"), eventId: v.id("events") },
  handler: async (ctx, args) => {
    // Check if already saved
    const existing = await ctx.db
      .query("savedEvents")
      .withIndex("by_userId", (q) => q.eq("userId", args.userId))
      .filter((q) => q.eq(q.field("eventId"), args.eventId))
      .first();
    if (!existing) {
      await ctx.db.insert("savedEvents", {
        userId: args.userId,
        eventId: args.eventId,
        savedAt: Date.now(),
      });
    }
  },
});

export const updateUserInterests = mutation({
  args: { userId: v.id("users"), tags: v.array(v.string()) },
  handler: async (ctx, args) => {
    // Update interest weights based on user selection
    for (const tag of args.tags) {
      const existing = await ctx.db
        .query("userInterests")
        .withIndex("by_userId", (q) => q.eq("userId", args.userId))
        .filter((q) => q.eq(q.field("tag"), tag))
        .first();
      
      if (existing) {
        await ctx.db.patch(existing._id, { weight: 0.8 });
      } else {
        await ctx.db.insert("userInterests", {
          userId: args.userId,
          tag,
          weight: 0.8,
          lastUpdated: Date.now(),
        });
      }
    }
  },
});

// convex/scrapers.ts - HTTP actions (webhooks from external scrapers)
export const onScraperWebhook = httpAction({
  args: { source: v.string(), events: v.array(v.object({ ... })) },
  handler: async (ctx, args) => {
    // Receive events from external scraper
    // Deduplicate, embed, and insert
    for (const rawEvent of args.events) {
      const embedding = await embedEvent(rawEvent);
      await ctx.runMutation(internal.events.upsertEvent, {
        rawEvent,
        embedding,
        source: args.source,
      });
    }
  },
});
"""
add_code_block(doc, endpoints_code)

add_heading(doc, '5. Frontend Structure (Next.js + shadcn/ui)', level=2)
doc.add_paragraph('Directory structure:')

fs_code = """app/
├── layout.tsx                 # Root layout with fonts, theme
├── page.tsx                   # Homepage (redirects to /feed or /onboarding)
├── onboarding/
│   └── page.tsx              # User interests + location picker
├── feed/
│   ├── page.tsx              # Personalized feed (main view)
│   ├── layout.tsx            # Feed layout with sidebar
│   └── [id]/
│       └── page.tsx          # Event detail page
├── saved/
│   └── page.tsx              # User's saved events
├── api/
│   ├── auth/[...nextauth]/
│   │   └── route.ts          # Clerk auth (if using Clerk webhook)
│   └── export-ics/
│       └── route.ts          # Generate .ics calendar file

components/
├── EventCard.tsx             # Reusable event card (list + grid)
├── EventFilter.tsx           # Tag/type/date filters
├── Map.tsx                   # Mapbox integration (proximity view)
├── SaveButton.tsx            # Save event toggle
├── EventForm.tsx             # Admin: manual event submission form
├── Navbar.tsx                # Top nav
├── Sidebar.tsx               # Filters sidebar
└── ui/                       # shadcn/ui components
    ├── button.tsx
    ├── card.tsx
    ├── input.tsx
    ├── select.tsx
    ├── dialog.tsx
    └── [more...]

lib/
├── convex.ts                 # Convex client init
├── utils.ts                  # Helpers (distance calc, date format)
└── scoring.ts                # Event ranking logic

hooks/
├── useEvents.ts              # SWR/TanStack Query for event fetch
├── useUser.ts                # User profile + interests
└── useSavedEvents.ts         # Saved events list
"""
add_code_block(doc, fs_code)

add_heading(doc, '6. User Journey (Happy Path)', level=2)

doc.add_paragraph('Day-of-hackathon user flow:', style='List Bullet')
doc.add_paragraph('1. User lands on homepage', style='List Number')
doc.add_paragraph('2. Redirected to /onboarding if new (no stored preferences)', style='List Number')
doc.add_paragraph('3. Pick 5 tags from 30 (AI, hackathon, web3, design, music, etc.)', style='List Number')
doc.add_paragraph('4. Enter city or "use my location"', style='List Number')
doc.add_paragraph('5. Redirect to /feed with personalized list + map', style='List Number')
doc.add_paragraph('6. See events ranked by: interest match (45%) + proximity (25%) + urgency (20%) + quality (10%)', style='List Number')
doc.add_paragraph('7. Click event card → detail page', style='List Number')
doc.add_paragraph('8. Click "Add to Calendar" (generates .ics, auto-opens calendar app)', style='List Number')
doc.add_paragraph('9. Click "Save" (stored in savedEvents table)', style='List Number')
doc.add_paragraph('10. View saved events in /saved tab', style='List Number')

add_heading(doc, '7. AI/Ranking Logic', level=2)

ranking_code = """// lib/scoring.ts
export function scoreEvent(
  event: Event,
  user: User,
  userInterests: UserInterest[]
): number {
  // 1. Interest similarity (pgvector cosine in Convex)
  const interestScore = event.embeddings 
    ? computeSimilarity(event.embeddings, userEmbedding) 
    : tagOverlap(event.tags, userInterests) * 0.8;

  // 2. Proximity (haversine distance)
  const distKm = haversine(
    { lat: user.latitude, lon: user.longitude },
    { lat: event.latitude, lon: event.longitude }
  );
  const proximityScore = event.isOnline ? 1.0 : 1.0 / (distKm + 1);

  // 3. Urgency (days until event)
  const daysUntil = (event.startDate - Date.now()) / (1000 * 60 * 60 * 24);
  const urgencyScore = 
    daysUntil > 60 ? 0.3 :
    daysUntil > 30 ? 0.5 :
    daysUntil > 7 ? 0.8 :
    daysUntil > 0 ? 1.0 : 0; // Don't show past events

  // 4. Quality signal (verified + registrations)
  const qualityScore = (event.organizerVerified ? 0.3 : 0) +
    (event.registeredCount || 0) / 1000 * 0.2;

  return (
    0.45 * interestScore +
    0.25 * proximityScore +
    0.20 * urgencyScore +
    0.10 * qualityScore
  );
}
"""
add_code_block(doc, ranking_code)

add_heading(doc, '8. Notification & Email Strategy', level=2)
doc.add_paragraph(
    'Day 1 MVP: Simple weekly digest via Resend. '
    'Users who opt-in receive a curated list of 5 events every Sunday.'
)

email_code = """// convex/email.ts
export const sendWeeklyDigest = internalMutation({
  args: { userId: v.id("users") },
  handler: async (ctx, args) => {
    const user = await ctx.db.get(args.userId);
    if (user.emailPreference !== "weekly") return;

    // Get 5 top-ranked events for this week
    const topEvents = await ctx.runQuery(internal.events.getFeed, {
      userId: args.userId,
      limit: 5,
    });

    // Send via Resend
    const html = generateDigestHtml(topEvents, user);
    await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${env.RESEND_API_KEY}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        from: "events@techaggregate.com",
        to: user.email,
        subject: "Your Weekly Event Digest",
        html,
      }),
    });
  },
});
"""
add_code_block(doc, email_code)

add_heading(doc, '9. Data Ingestion Pipeline (Day-of)', level=2)
doc.add_paragraph('Scrapers run hourly via Vercel Cron or manual trigger:')

pipeline_code = """
Source 1: Devpost (RSS)
→ Fetch & parse feed
→ Extract title, link, date, tags
→ Embed with OpenAI
→ Call Convex webhook
→ Upsert into events table

Source 2: MLH (JSON API)
→ GET /api/seasons
→ Parse hackathons
→ Same embedding + upsert flow

Source 3: confs.tech (JSON)
→ GET https://raw.githubusercontent.com/...
→ Parse conferences
→ Upsert as "conference" event type

Source 4: Luma (scraper)
→ Playwright to fetch dynamic JS-rendered page
→ Extract event cards
→ Parse dates, descriptions
→ Geocode location
→ Embed + upsert

All sources:
1. Check for duplicates (similarity > 0.92 in embeddings)
2. If duplicate, merge (keep newer, update last_seen_at)
3. If new, insert
4. Log results to scraperLogs table
"""
add_code_block(doc, pipeline_code)

add_heading(doc, '10. Deployment on Hackathon Day', level=2)
doc.add_paragraph('Frontend (Vercel):', style='List Bullet')
doc.add_paragraph('$ npm run build && npm run deploy', style='List Bullet')
doc.add_paragraph('Backend (Convex):', style='List Bullet')
doc.add_paragraph('$ npx convex deploy', style='List Bullet')
doc.add_paragraph('Scraper jobs (external, triggers webhooks to Convex):', style='List Bullet')
doc.add_paragraph('$ node scripts/scrape-all.ts (runs hourly via GitHub Actions or manual trigger)', style='List Bullet')

# ==================== PART 2: SIMPLIFIED PROTOTYPE ====================
doc.add_page_break()
add_heading(doc, 'PART 2: SIMPLIFIED PROTOTYPE (For Testing Before Hackathon)', level=1)

doc.add_paragraph(
    'This is a lean, focused version to test just the event fetching & aggregation core. '
    'Use this now to identify challenges and debug scrapers without building the full UI.'
)

add_heading(doc, '1. Simplified Stack', level=2)
doc.add_paragraph('• Backend: Node.js + Express (or Convex, but simpler HTTP API)', style='List Bullet')
doc.add_paragraph('• Database: SQLite (local) or single Convex database', style='List Bullet')
doc.add_paragraph('• Frontend: React + HTML (no shadcn/ui yet)', style='List Bullet')
doc.add_paragraph('• Scrapers: Simple Node.js scripts', style='List Bullet')
doc.add_paragraph('• No auth, no notifications, no maps — just aggregation + display', style='List Bullet')

add_heading(doc, '2. Simplified Data Schema', level=2)

proto_schema = """// SQLite or Convex table
events (
  id TEXT PRIMARY KEY,
  title TEXT,
  description TEXT,
  startDate UNIX_TIMESTAMP,
  endDate UNIX_TIMESTAMP,
  location TEXT,
  eventType TEXT,              // "hackathon", "conference"
  source TEXT,                 // "devpost", "mlh", "luma"
  sourceId TEXT,               // original event ID
  url TEXT,                    // link to event
  tags TEXT,                   // JSON array: ["AI", "hackathon"]
  registeredCount INT,
  isFree BOOLEAN,
  lastSeenAt UNIX_TIMESTAMP,
  createdAt UNIX_TIMESTAMP
);

scraperLogs (
  id TEXT PRIMARY KEY,
  source TEXT,
  status TEXT,                 // "success", "error"
  eventsAdded INT,
  eventsDeduplicated INT,
  error TEXT,
  completedAt UNIX_TIMESTAMP
);
"""
add_code_block(doc, proto_schema)

add_heading(doc, '3. API (Express or Convex HTTP)', level=2)

proto_api = """// Get all events (paginated)
GET /api/events?limit=50&offset=0
Response: { events: [...], total: 1200 }

// Get events by source
GET /api/events?source=devpost
Response: { events: [...] }

// Get events by type
GET /api/events?type=hackathon
Response: { events: [...] }

// Get scraper status
GET /api/scrapers/logs
Response: { logs: [...] }

// Manual trigger scraper
POST /api/scrapers/run?source=devpost
Response: { status: "running" }

// Simple deduplication check
POST /api/events/deduplicate
Body: { events: [...] }
Response: { merged: 5, new: 10 }
"""
add_code_block(doc, proto_api)

add_heading(doc, '4. Frontend (React Table)', level=2)

proto_frontend = """import React, { useState, useEffect } from 'react';

export default function PrototypeApp() {
  const [events, setEvents] = useState([]);
  const [source, setSource] = useState('all');
  const [loading, setLoading] = useState(false);

  const fetchEvents = async () => {
    setLoading(true);
    const res = await fetch(
      `/api/events${source !== 'all' ? `?source=${source}` : ''}`
    );
    const data = await res.json();
    setEvents(data.events);
    setLoading(false);
  };

  useEffect(() => {
    fetchEvents();
  }, [source]);

  return (
    <div style={{ padding: '20px' }}>
      <h1>Event Aggregator Prototype</h1>
      
      <select onChange={(e) => setSource(e.target.value)}>
        <option value="all">All Sources</option>
        <option value="devpost">Devpost</option>
        <option value="mlh">MLH</option>
        <option value="luma">Luma</option>
      </select>

      <button onClick={fetchEvents}>Refresh</button>
      
      {loading && <p>Loading...</p>}

      <table border="1" style={{ width: '100%' }}>
        <thead>
          <tr>
            <th>Title</th>
            <th>Date</th>
            <th>Location</th>
            <th>Source</th>
            <th>Type</th>
            <th>Registered</th>
          </tr>
        </thead>
        <tbody>
          {events.map((event) => (
            <tr key={event.id}>
              <td><a href={event.url}>{event.title}</a></td>
              <td>{new Date(event.startDate * 1000).toLocaleDateString()}</td>
              <td>{event.location}</td>
              <td>{event.source}</td>
              <td>{event.eventType}</td>
              <td>{event.registeredCount || 'N/A'}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p>Total: {events.length} events</p>
    </div>
  );
}
"""
add_code_block(doc, proto_frontend)

add_heading(doc, '5. Scraper Scripts (Node.js)', level=2)

scraper_code = """// scripts/scrapeDevpost.ts
import * as cheerio from 'cheerio';
import fetch from 'node-fetch';

async function scrapeDevpost() {
  console.log('[Devpost] Starting scrape...');
  const url = 'https://devpost.com/api/hackathons?limit=100';
  
  try {
    const res = await fetch(url);
    const data = await res.json();
    
    const events = data.map((h) => ({
      title: h.title,
      startDate: new Date(h.begins_at).getTime() / 1000,
      endDate: new Date(h.ends_at).getTime() / 1000,
      location: h.city,
      eventType: 'hackathon',
      source: 'devpost',
      sourceId: h.id,
      url: h.url,
      tags: ['hackathon', 'coding'],
      registeredCount: h.participant_count || 0,
      isFree: true,
    }));

    // Post to backend
    const uploadRes = await fetch('http://localhost:3000/api/events/ingest', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ source: 'devpost', events }),
    });

    const result = await uploadRes.json();
    console.log(`[Devpost] Added ${result.added}, Deduplicated ${result.deduplicated}`);
  } catch (err) {
    console.error('[Devpost] Error:', err);
  }
}

scrapeDevpost();

// scripts/scrapeLuma.ts
// Similar structure, but uses Playwright for JS rendering
import { chromium } from 'playwright';

async function scrapeLuma() {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('https://lu.ma/events?place=NYC');
  
  // Wait for dynamic content
  await page.waitForSelector('[data-testid="event-card"]');
  
  const events = await page.locator('[data-testid="event-card"]').all();
  const scraped = [];
  
  for (const eventEl of events) {
    const title = await eventEl.locator('[data-testid="title"]').textContent();
    const dateStr = await eventEl.locator('[data-testid="date"]').textContent();
    const url = await eventEl.locator('a').getAttribute('href');
    
    scraped.push({
      title,
      startDate: parseDate(dateStr),
      location: 'NYC',
      eventType: 'event',
      source: 'luma',
      sourceId: url.split('/').pop(),
      url,
      tags: [],
      isFree: true,
    });
  }

  // Post to backend
  await fetch('http://localhost:3000/api/events/ingest', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source: 'luma', events: scraped }),
  });

  await browser.close();
}

scrapeLuma();
"""
add_code_block(doc, scraper_code)

add_heading(doc, '6. Deduplication Logic (Prototype)', level=2)

dedup_code = """// Simple string-based dedup
function deduplicateEvents(newEvents, existingEvents) {
  const merged = [];
  const deduplicated = [];

  for (const newEvent of newEvents) {
    const similar = existingEvents.find(
      (e) =>
        similarity(e.title, newEvent.title) > 0.85 &&
        Math.abs(e.startDate - newEvent.startDate) < 86400 * 2 // within 2 days
    );

    if (similar) {
      // Update metadata, don't duplicate
      deduplicated.push({
        existingId: similar.id,
        mergedWith: newEvent.source,
      });
    } else {
      merged.push(newEvent);
    }
  }

  return { merged, deduplicated };
}

// Levenshtein distance for string similarity
function similarity(a, b) {
  const len = Math.max(a.length, b.length);
  const dist = levenshteinDistance(a, b);
  return 1 - dist / len;
}
"""
add_code_block(doc, dedup_code)

add_heading(doc, '7. Testing Workflow (Pre-Hackathon)', level=2)

doc.add_paragraph('Day-before simulation:')
doc.add_paragraph('1. Run each scraper individually and log output', style='List Number')
doc.add_paragraph('2. Check deduplication: how many duplicates found?', style='List Number')
doc.add_paragraph('3. Verify date parsing: are all dates correct in DB?', style='List Number')
doc.add_paragraph('4. Test location parsing: city extraction, geocoding', style='List Number')
doc.add_paragraph('5. UI test: can you view all events in a table?', style='List Number')
doc.add_paragraph('6. Performance: how long does a full scrape take?', style='List Number')

doc.add_paragraph('Expected challenges to identify:')
doc.add_paragraph('• Luma JS rendering slow → increase timeout, maybe use cache', style='List Bullet')
doc.add_paragraph('• MLH API rate limit → implement backoff', style='List Bullet')
doc.add_paragraph('• Date parsing inconsistent → standardize to ISO8601', style='List Bullet')
doc.add_paragraph('• Duplicate events not caught → improve similarity threshold', style='List Bullet')
doc.add_paragraph('• Memory spike during scrape → implement batch inserts', style='List Bullet')

add_heading(doc, '8. Transition from Prototype to Production', level=2)

doc.add_paragraph('Once you&apos;ve tested aggregation, add layers:')
doc.add_paragraph('Phase 1 (done): Event ingestion + deduplication', style='List Number')
doc.add_paragraph('Phase 2 (add on day 1, afternoon): AI embeddings + ranking', style='List Number')
doc.add_paragraph('Phase 3 (add if time): User onboarding + personalized feed', style='List Number')
doc.add_paragraph('Phase 4 (add if time): Map + calendar export', style='List Number')
doc.add_paragraph('Phase 5 (after hackathon): Notifications, organizer dashboard', style='List Number')

# Save document
output_path = '/vercel/share/v0-project/public/MVP-Architecture-Production-Prototype.docx'
doc.save(output_path)
print(f"✓ Document saved to {output_path}")
