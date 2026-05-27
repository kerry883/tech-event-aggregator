#!/usr/bin/env python3
"""
Generate Convex-based Prototype Setup Guide to fetch 50-100 events
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_code_block(doc, code, language=""):
    p = doc.add_paragraph(code, style='Normal')
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(8)
    p.paragraph_format.left_indent = Inches(0.25)

def create_prototype_guide():
    doc = Document()
    
    # Title
    title = doc.add_heading('Convex-Based Prototype Guide', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle = doc.add_paragraph('Step-by-Step to Fetch 50-100 Events Pre-Hackathon')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Intro
    doc.add_heading('Overview', level=1)
    doc.add_paragraph(
        'This prototype uses Convex backend with simple event fetching from Devpost (RSS) '
        'and Luma (web scraping). Goal: Get 50-100 aggregated events into Convex database, '
        'test deduplication logic, and identify real challenges before hackathon day.'
    )
    
    # ==================== SECTION 1: Setup ====================
    doc.add_heading('1. Project Setup', level=1)
    
    doc.add_paragraph('Step 1.1: Create a new Next.js project with Convex', style='List Number')
    setup1 = """npm create convex@latest -- --template next-app
cd my-events-app
npm install"""
    add_code_block(doc, setup1)
    
    doc.add_paragraph('Step 1.2: Install additional dependencies', style='List Number')
    deps = """npm install rss-parser playwright cheerio openai dotenv
npm install -D typescript @types/node"""
    add_code_block(doc, deps)
    
    # ==================== SECTION 2: Convex Schema ====================
    doc.add_heading('2. Set Up Convex Schema', level=1)
    
    doc.add_paragraph('File: convex/schema.ts', style='List Number')
    schema = """import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  events: defineTable({
    title: v.string(),
    description: v.string(),
    source: v.string(), // "devpost" or "luma"
    sourceId: v.string(),
    sourceUrl: v.string(),
    startDate: v.number(), // unix timestamp
    endDate: v.number(),
    location: v.optional(v.string()),
    category: v.string(),
    tags: v.array(v.string()),
    isFree: v.boolean(),
    isOnline: v.boolean(),
    createdAt: v.number(),
    isDuplicate: v.boolean(),
    duplicateOf: v.optional(v.id("events")),
  })
  .index("by_source_sourceId", ["source", "sourceId"])
  .index("by_startDate", ["startDate"]),

  scraperLogs: defineTable({
    source: v.string(),
    eventsFetched: v.number(),
    eventsAdded: v.number(),
    eventsDuplicate: v.number(),
    status: v.string(),
    error: v.optional(v.string()),
    executedAt: v.number(),
    duration: v.number(),
  }).index("by_source", ["source"]),
});"""
    add_code_block(doc, schema)
    
    # ==================== SECTION 3: Scraper Scripts ====================
    doc.add_heading('3. Create Scraper Scripts', level=1)
    
    doc.add_heading('3.1: Devpost Scraper (RSS-based)', level=2)
    doc.add_paragraph('File: lib/scrapers/devpostScraper.ts')
    
    devpost_scraper = """import Parser from 'rss-parser';

interface DevpostEvent {
  title: string;
  description: string;
  sourceUrl: string;
  startDate: number;
  sourceId: string;
}

const parser = new Parser();

export async function scrapeDevpost(): Promise<DevpostEvent[]> {
  try {
    const feed = await parser.parseURL(
      'https://devpost.com/api/hackathons?page=0'
    );
    
    const events: DevpostEvent[] = feed.items
      ?.slice(0, 25) // Limit to 25 per source
      ?.map((item) => ({
        title: item.title || 'Untitled',
        description: item.content || item.summary || '',
        sourceUrl: item.link || '',
        startDate: new Date(item.pubDate || Date.now()).getTime(),
        sourceId: item.guid || item.link || '',
      })) || [];

    console.log(`[Devpost] Fetched ${events.length} events`);
    return events;
  } catch (error) {
    console.error('[Devpost] Error:', error);
    return [];
  }
}"""
    add_code_block(doc, devpost_scraper)
    
    doc.add_heading('3.2: Luma Scraper (Web Scraping)', level=2)
    doc.add_paragraph('File: lib/scrapers/lumaScraper.ts')
    
    luma_scraper = """import { chromium } from 'playwright';

interface LumaEvent {
  title: string;
  description: string;
  sourceUrl: string;
  startDate: number;
  sourceId: string;
}

export async function scrapeLuma(): Promise<LumaEvent[]> {
  const browser = await chromium.launch();
  const page = await browser.newPage();

  try {
    // Luma calendar public page
    await page.goto('https://lu.ma/search', {
      waitUntil: 'networkidle',
      timeout: 10000,
    });

    // Wait for event cards to load
    await page.waitForSelector('[data-testid="event-card"]', {
      timeout: 5000,
    }).catch(() => console.log('No events found'));

    // Extract event data
    const events = await page.evaluate(() => {
      const eventElements = document.querySelectorAll('[data-testid="event-card"]');
      return Array.from(eventElements)
        .slice(0, 25) // Limit to 25 per source
        .map((el) => ({
          title: el.querySelector('[data-testid="event-title"]')?.textContent || '',
          description: el.querySelector('[data-testid="event-description"]')?.textContent || '',
          sourceUrl: (el.querySelector('a') as HTMLAnchorElement)?.href || '',
          startDate: new Date(
            el.querySelector('[data-testid="event-date"]')?.textContent || Date.now()
          ).getTime(),
          sourceId: (el as any)?.id || Math.random().toString(),
        }));
    });

    console.log(`[Luma] Fetched ${events.length} events`);
    return events as LumaEvent[];
  } catch (error) {
    console.error('[Luma] Error:', error);
    return [];
  } finally {
    await browser.close();
  }
}"""
    add_code_block(doc, luma_scraper)
    
    doc.add_heading('3.3: MLH Scraper (JSON API)', level=2)
    doc.add_paragraph('File: lib/scrapers/mlhScraper.ts')
    
    mlh_scraper = """interface MLHEvent {
  title: string;
  description: string;
  sourceUrl: string;
  startDate: number;
  sourceId: string;
}

export async function scrapeMlh(): Promise<MLHEvent[]> {
  try {
    // MLH publishes a public JSON feed
    const response = await fetch('https://mlh.io/api/hackathons.json', {
      timeout: 10000,
    });
    
    const data = await response.json();
    
    const events: MLHEvent[] = data.slice(0, 25).map((hackathon: any) => ({
      title: hackathon.name,
      description: hackathon.description || '',
      sourceUrl: hackathon.url,
      startDate: new Date(hackathon.starts_at).getTime(),
      sourceId: hackathon.id?.toString() || hackathon.name,
    }));

    console.log(`[MLH] Fetched ${events.length} events`);
    return events;
  } catch (error) {
    console.error('[MLH] Error:', error);
    return [];
  }
}"""
    add_code_block(doc, mlh_scraper)
    
    # ==================== SECTION 4: Deduplication Logic ====================
    doc.add_heading('4. Deduplication Logic', level=1)
    
    doc.add_paragraph(
        'This is CRITICAL for testing. Before hackathon, you need to validate '
        'that duplicates are correctly identified and merged.'
    )
    
    dedup = """// lib/dedup.ts
function levenshteinDistance(a: string, b: string): number {
  const matrix: number[][] = [];

  for (let i = 0; i <= b.length; i++) {
    matrix[i] = [i];
  }
  for (let j = 0; j <= a.length; j++) {
    matrix[0][j] = j;
  }

  for (let i = 1; i <= b.length; i++) {
    for (let j = 1; j <= a.length; j++) {
      if (b.charAt(i - 1) === a.charAt(j - 1)) {
        matrix[i][j] = matrix[i - 1][j - 1];
      } else {
        matrix[i][j] = Math.min(
          matrix[i - 1][j - 1] + 1,
          matrix[i][j - 1] + 1,
          matrix[i - 1][j] + 1
        );
      }
    }
  }

  return matrix[b.length][a.length];
}

function similarity(a: string, b: string): number {
  const distance = levenshteinDistance(a, b);
  const maxLength = Math.max(a.length, b.length);
  return 1 - distance / maxLength;
}

export interface ScrapedEvent {
  title: string;
  description: string;
  sourceUrl: string;
  startDate: number;
  sourceId: string;
}

export interface DBEvent {
  _id: string;
  title: string;
  startDate: number;
  sourceUrl: string;
}

/**
 * Check if scrapedEvent is a duplicate of existing DB events
 * Returns: null (no duplicate) or _id of matching event
 */
export function findDuplicate(
  scrapedEvent: ScrapedEvent,
  existingEvents: DBEvent[]
): string | null {
  for (const dbEvent of existingEvents) {
    // 1. Same source & sourceId = definitely duplicate
    if (scrapedEvent.sourceId === dbEvent.sourceUrl) {
      console.log(`Duplicate found (same source): ${scrapedEvent.title}`);
      return dbEvent._id;
    }

    // 2. Title similarity > 85% AND date within 2 days
    const titleSim = similarity(
      scrapedEvent.title.toLowerCase(),
      dbEvent.title.toLowerCase()
    );
    const daysDifference = Math.abs(
      (scrapedEvent.startDate - dbEvent.startDate) / (1000 * 60 * 60 * 24)
    );

    if (titleSim > 0.85 && daysDifference <= 2) {
      console.log(
        `Duplicate found (title+date match): ${scrapedEvent.title} (sim: ${titleSim.toFixed(2)})`
      );
      return dbEvent._id;
    }
  }

  return null; // No duplicate found
}"""
    add_code_block(doc, dedup)
    
    # ==================== SECTION 5: Convex Action ====================
    doc.add_heading('5. Create Convex Action to Run Scrapers', level=1)
    
    doc.add_paragraph('File: convex/scrapeEvents.ts')
    
    action_code = """import { action } from "./_generated/server";
import { v } from "convex/values";
import { api } from "./_generated/api";
import { scrapeDevpost } from "../lib/scrapers/devpostScraper";
import { scrapeLuma } from "../lib/scrapers/lumaScraper";
import { scrapeMlh } from "../lib/scrapers/mlhScraper";
import { findDuplicate } from "../lib/dedup";

export const scrapeAllSources = action({
  handler: async (ctx) => {
    const startTime = Date.now();
    const results = {
      devpost: { fetched: 0, added: 0, duplicate: 0, error: null as string | null },
      luma: { fetched: 0, added: 0, duplicate: 0, error: null as string | null },
      mlh: { fetched: 0, added: 0, duplicate: 0, error: null as string | null },
    };

    try {
      console.log("[Scraper] Starting full scrape...");

      // Fetch from all sources in parallel
      const [devpostEvents, lumaEvents, mlhEvents] = await Promise.all([
        scrapeDevpost().catch((e) => {
          results.devpost.error = e.message;
          return [];
        }),
        scrapeLuma().catch((e) => {
          results.luma.error = e.message;
          return [];
        }),
        scrapeMlh().catch((e) => {
          results.mlh.error = e.message;
          return [];
        }),
      ]);

      results.devpost.fetched = devpostEvents.length;
      results.luma.fetched = lumaEvents.length;
      results.mlh.fetched = mlhEvents.length;

      // Get existing events from DB to check for duplicates
      const existingEvents = await ctx.runQuery(api.queries.getAllEvents);

      // Process Devpost events
      for (const event of devpostEvents) {
        const duplicateId = findDuplicate(event, existingEvents);
        if (duplicateId) {
          results.devpost.duplicate++;
          // Link as duplicate in DB
          await ctx.runMutation(api.mutations.markDuplicate, {
            eventId: duplicateId,
            duplicateEventData: {
              ...event,
              source: "devpost",
              category: "hackathon",
              tags: ["devpost", "tech"],
              isFree: true,
              isOnline: false,
            },
          });
        } else {
          results.devpost.added++;
          // Insert new event
          await ctx.runMutation(api.mutations.insertEvent, {
            title: event.title,
            description: event.description,
            source: "devpost",
            sourceId: event.sourceId,
            sourceUrl: event.sourceUrl,
            startDate: event.startDate,
            endDate: event.startDate + 24 * 60 * 60 * 1000,
            category: "hackathon",
            tags: ["devpost", "tech"],
            isFree: true,
            isOnline: false,
          });
        }
      }

      // Process Luma events (same logic)
      for (const event of lumaEvents) {
        const duplicateId = findDuplicate(event, existingEvents);
        if (duplicateId) {
          results.luma.duplicate++;
        } else {
          results.luma.added++;
          await ctx.runMutation(api.mutations.insertEvent, {
            title: event.title,
            description: event.description,
            source: "luma",
            sourceId: event.sourceId,
            sourceUrl: event.sourceUrl,
            startDate: event.startDate,
            endDate: event.startDate + 2 * 60 * 60 * 1000,
            category: "community",
            tags: ["luma", "tech", "event"],
            isFree: false,
            isOnline: false,
          });
        }
      }

      // Process MLH events (same logic)
      for (const event of mlhEvents) {
        const duplicateId = findDuplicate(event, existingEvents);
        if (duplicateId) {
          results.mlh.duplicate++;
        } else {
          results.mlh.added++;
          await ctx.runMutation(api.mutations.insertEvent, {
            title: event.title,
            description: event.description,
            source: "mlh",
            sourceId: event.sourceId,
            sourceUrl: event.sourceUrl,
            startDate: event.startDate,
            endDate: event.startDate + 2 * 24 * 60 * 60 * 1000,
            category: "hackathon",
            tags: ["mlh", "hackathon"],
            isFree: true,
            isOnline: false,
          });
        }
      }

      const duration = Date.now() - startTime;

      // Log results
      for (const [source, data] of Object.entries(results)) {
        await ctx.runMutation(api.mutations.logScraperRun, {
          source,
          eventsFetched: data.fetched,
          eventsAdded: data.added,
          eventsDuplicate: data.duplicate,
          status: data.error ? "partial" : "success",
          error: data.error,
          duration,
        });
      }

      console.log("[Scraper] Complete", results);
      return results;
    } catch (error) {
      console.error("[Scraper] Fatal error:", error);
      throw error;
    }
  },
});"""
    add_code_block(doc, action_code)
    
    # ==================== SECTION 6: Mutations ====================
    doc.add_heading('6. Convex Mutations', level=1)
    
    mutations_code = """// convex/mutations.ts
import { mutation } from "./_generated/server";
import { v } from "convex/values";

export const insertEvent = mutation({
  args: {
    title: v.string(),
    description: v.string(),
    source: v.string(),
    sourceId: v.string(),
    sourceUrl: v.string(),
    startDate: v.number(),
    endDate: v.number(),
    category: v.string(),
    tags: v.array(v.string()),
    isFree: v.boolean(),
    isOnline: v.boolean(),
  },
  handler: async (ctx, args) => {
    return await ctx.db.insert("events", {
      ...args,
      createdAt: Date.now(),
      isDuplicate: false,
    });
  },
});

export const markDuplicate = mutation({
  args: {
    eventId: v.id("events"),
    duplicateEventData: v.any(),
  },
  handler: async (ctx, args) => {
    // Insert duplicate entry linked to original
    return await ctx.db.insert("events", {
      ...args.duplicateEventData,
      createdAt: Date.now(),
      isDuplicate: true,
      duplicateOf: args.eventId,
    });
  },
});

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
      ...args,
      executedAt: Date.now(),
    });
  },
});"""
    add_code_block(doc, mutations_code)
    
    # ==================== SECTION 7: Queries ====================
    doc.add_heading('7. Convex Queries', level=1)
    
    queries_code = """// convex/queries.ts
import { query } from "./_generated/server";

export const getAllEvents = query({
  handler: async (ctx) => {
    const events = await ctx.db.query("events").collect();
    return events.filter((e) => !e.isDuplicate); // Only return unique events
  },
});

export const getEventCount = query({
  handler: async (ctx) => {
    const events = await ctx.db.query("events").collect();
    const unique = events.filter((e) => !e.isDuplicate).length;
    const duplicates = events.filter((e) => e.isDuplicate).length;
    return { unique, duplicates, total: events.length };
  },
});

export const getScraperLogs = query({
  handler: async (ctx) => {
    return await ctx.db
      .query("scraperLogs")
      .order("desc")
      .take(100);
  },
});"""
    add_code_block(doc, queries_code)
    
    # ==================== SECTION 8: Running the Prototype ====================
    doc.add_heading('8. Running the Prototype', level=1)
    
    doc.add_paragraph('Step 1: Start Convex local development', style='List Number')
    step1 = """npx convex dev"""
    add_code_block(doc, step1)
    
    doc.add_paragraph('Step 2: In another terminal, run the scraper', style='List Number')
    step2 = """# Create app/manual-test/page.tsx with this:
'use client';
import { api } from "@/convex/_generated/api";
import { useMutation, useQuery } from "convex/react";

export default function ManualTest() {
  const scrapeAction = useMutation(api.scrapeEvents.scrapeAllSources);
  const eventCount = useQuery(api.queries.getEventCount);
  const logs = useQuery(api.queries.getScraperLogs);

  return (
    <div className="p-8">
      <h1>Event Scraper Test</h1>
      <button
        onClick={() => scrapeAction({})}
        className="px-4 py-2 bg-blue-500 text-white rounded"
      >
        Run Scraper
      </button>

      <div className="mt-8">
        <h2>Events: {eventCount?.unique} unique, {eventCount?.duplicates} duplicates</h2>
      </div>

      <div className="mt-8">
        <h2>Scraper Logs:</h2>
        <pre>{JSON.stringify(logs, null, 2)}</pre>
      </div>
    </div>
  );
}"""
    add_code_block(doc, step2)
    
    doc.add_paragraph(
        'Step 3: Navigate to http://localhost:3000/manual-test and click "Run Scraper"'
    )
    
    # ==================== SECTION 9: Testing Checklist ====================
    doc.add_heading('9. Testing Checklist', level=1)
    
    checks = [
        "✓ Can connect to Convex dev environment",
        "✓ Can fetch from Devpost RSS (check console logs)",
        "✓ Can fetch from Luma via Playwright (may timeout first time)",
        "✓ Can fetch from MLH API",
        "✓ Total events: ~50-75 from all sources",
        "✓ Deduplication: Run scraper twice, check duplicate count",
        "✓ Duplicate detection: Manually verify 5-10 duplicates are correct",
        "✓ Database indexes: Queries return results in <100ms",
        "✓ Error handling: One scraper fails, others still work",
        "✓ Scraper logs: All runs logged with accurate counts",
    ]
    
    for check in checks:
        doc.add_paragraph(check, style='List Bullet')
    
    # ==================== SECTION 10: Challenges to Watch For ====================
    doc.add_heading('10. Challenges & Solutions to Test', level=1)
    
    challenges = {
        "RSS Parse Error": "Devpost RSS may have malformed dates. Test with try/catch and fallback to current date.",
        "Playwright Timeout": "Luma may take 30+ seconds to load. Set timeout to 15s, fall back to static page.",
        "Duplicate Threshold": "Is 85% similarity too high/low? Run 100 events, manually check misses and false positives.",
        "Date Timezone Issues": "Events may be in different timezones. Always convert to UTC before storing.",
        "Missing Location": "Some events have no location. Store as 'online' or null, handle in UI.",
        "Rate Limits": "Playwright may hit rate limits. Add 500ms delay between requests.",
        "Memory Spikes": "Playwright keeps browser open. Test with 4-5 sources running in parallel.",
        "Duplicate Merge": "If duplicate found, should we merge descriptions? Test both approaches.",
    }
    
    for challenge, solution in challenges.items():
        doc.add_heading(challenge, level=3)
        doc.add_paragraph(solution)
    
    # ==================== SECTION 11: Transition to Full MVP ====================
    doc.add_heading('11. Transitioning to Full MVP (Hackathon Day)', level=1)
    
    transition = """Once you've tested the prototype and validated:
    1. 50-100 events successfully fetched & aggregated
    2. Deduplication logic works reliably
    3. No major scraper failures
    
    On hackathon day morning:
    
    Phase 1 (0-2h): Add more sources
    - Add 2 more RSS sources (e.g., conference.tech, devpost)
    - Results: 100-150 events
    
    Phase 2 (2-4h): Add personalization
    - Add user interests table + preference mutations
    - Implement basic ranking (interest + proximity)
    
    Phase 3 (4-6h): Build UI
    - Create EventCard component
    - Create Feed page with infinite scroll
    - Add filter sidebar
    
    Phase 4 (6-8h): Map & Search
    - Integrate Mapbox
    - Add search bar with Convex query
    
    Phase 5 (8-10h): Polish & Deploy
    - Dark mode toggle
    - Mobile responsive
    - Deploy to Vercel + Convex Cloud
    - Add email digest via Resend (optional)"""
    
    doc.add_paragraph(transition)
    
    # Save document
    doc.save('/vercel/share/v0-project/public/Convex-Prototype-Setup-Guide.docx')
    print("✅ Generated: Convex-Prototype-Setup-Guide.docx")

create_prototype_guide()
