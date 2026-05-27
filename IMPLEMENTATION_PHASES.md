# Implementation Phases Flowchart & Troubleshooting Guide

## Complete Build Timeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 1: SETUP (1h)                           │
├─────────────────────────────────────────────────────────────────┤
│ 1. pnpm install (deps)                                           │
│ 2. pnpm exec convex init (backend)                               │
│ 3. Configure Tailwind + shadcn/ui                                │
│ 4. Verify: pnpm dev works on localhost:3000                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                PHASE 2: SCHEMA (1.5h)                            │
├─────────────────────────────────────────────────────────────────┤
│ 1. Create convex/schema.ts (events, scraperLogs tables)          │
│ 2. Create convex/mutations.ts (insertEvent, getEventCount)       │
│ 3. Run: pnpm exec convex dev (generate types)                    │
│ 4. Verify: No TypeScript errors                                  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│              PHASE 3: SCRAPERS (2h)                              │
├─────────────────────────────────────────────────────────────────┤
│ Parallel development:                                            │
│                                                                  │
│ Devpost Scraper        Luma Scraper        MLH Scraper          │
│ ├─ RSS parsing         ├─ Playwright       ├─ Axios fetch       │
│ ├─ Cheerio HTML        ├─ Cheerio parse    ├─ JSON parse        │
│ └─ 25-30 events        └─ 25-30 events     └─ 25-30 events      │
│                                                                  │
│ + scraperUtils.ts (normalize, dedupe functions)                 │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│         PHASE 4: AGGREGATION ENGINE (1.5h)                       │
├─────────────────────────────────────────────────────────────────┤
│ 1. Create convex/actions.ts:                                     │
│    - aggregateAllEvents() action                                 │
│    - Parallel Promise.all() for 3 scrapers                       │
│    - Deduplication loop (85% threshold)                          │
│    - Error handling + mock fallback                              │
│ 2. Add logging for debugging                                     │
│ 3. Test: Run 1 scrape, verify results                            │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│            PHASE 5: FRONTEND UI (1.5h)                           │
├─────────────────────────────────────────────────────────────────┤
│ 1. app/page.tsx (main dashboard)                                 │
│ 2. components/EventsTable.tsx (display events)                   │
│ 3. components/ScraperLogs.tsx (history)                          │
│ 4. components/Stats.tsx (metrics)                                │
│ 5. components/ConvexClientProvider.tsx (sync)                    │
│                                                                  │
│ Features:                                                        │
│ ✓ Real-time updates (useQuery hooks)                             │
│ ✓ Responsive design (Tailwind)                                   │
│ ✓ Loading states (button spinners)                               │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│              PHASE 6: TESTING & DEBUG (1h)                       │
├─────────────────────────────────────────────────────────────────┤
│ ✓ Manual testing: Click "Start Scraper"                          │
│ ✓ Check console logs for errors                                  │
│ ✓ Verify 8 mock events load                                      │
│ ✓ Fix TypeScript errors                                          │
│ ✓ Document challenges & solutions                                │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                    PROTOTYPE READY ✅
```

---

## Detailed Phase Breakdown

### PHASE 1: Setup & Infrastructure (1 hour)

**What happens:**
```
Step 1: Install Node packages (pnpm install)
└─ Downloads 200+ npm packages
   ├─ next@16, react@19
   ├─ convex (backend)
   ├─ tailwindcss@4, shadcn/ui
   ├─ playwright, cheerio, axios (scrapers)
   └─ typescript, linting tools

Step 2: Initialize Convex
└─ Creates convex/ directory
   ├─ convex/_generated/ (auto-generated types)
   ├─ Convex CLI prompts for account
   └─ Creates .env.local with deployment key

Step 3: Verify environment
└─ pnpm dev (starts Next.js)
└─ pnpm exec convex dev (starts Convex backend)
```

**Terminal output to expect:**
```
✓ Packages installed
✓ Convex initialized successfully
✓ Ready in 1234ms
```

**If stuck here:**
- Clear node_modules: `rm -rf node_modules && pnpm install`
- Check Node version: `node --version` (should be 18+)
- Try: `pnpm install --force`

---

### PHASE 2: Database Schema (1.5 hours)

**What happens:**
```
Step 1: Define events table
└─ Columns: title, description, date, type, source, URL
   Each field has a type (string, boolean, number, etc.)

Step 2: Define scraperLogs table
└─ Columns: runId, source, eventsFound, executionTime
   Tracks every scraper execution

Step 3: Create mutations (insert, query operations)
└─ insertEvent: Save event to database
└─ getAllEvents: Fetch all events
└─ getEventCount: Count stats by type/source

Step 4: Generate TypeScript types
└─ Run: pnpm exec convex dev
└─ Creates convex/_generated/api.d.ts
└─ TypeScript now knows all available functions
```

**Files created:**
```
convex/
├─ schema.ts (table definitions)
├─ mutations.ts (read/write operations)
└─ _generated/
   └─ api.d.ts (TypeScript types for frontend)
```

**If stuck here:**
- Ensure convex/schema.ts has correct syntax
- Check for typos in v.string(), v.number() calls
- Run: `pnpm exec convex dev --once` to regenerate types

---

### PHASE 3: Event Scrapers (2 hours)

**What happens:**

#### Devpost Scraper (40 minutes)
```
1. Understanding RSS format:
   - Devpost publishes RSS feed of hackathons
   - Contains: title, date, description, link
   - No network request issues (public RSS)

2. Implementation:
   - Use rss-parser library to fetch & parse
   - Extract fields from each <item>
   - Normalize dates to ISO format
   - Return array of RawEvent objects

3. Testing:
   - Log results: console.log(`Found ${events.length} from Devpost`)
   - Check dates are parsed correctly
   - Verify 25-30 events returned
```

#### Luma Scraper (40 minutes)
```
1. Understanding Luma events:
   - Luma renders events with JavaScript
   - Need browser automation (can't just fetch HTML)
   - Lots of tech events, very active

2. Implementation:
   - Launch Playwright browser
   - Navigate to Luma event search page
   - Wait for JS to load events
   - Use Cheerio to parse rendered HTML
   - Extract: title, date, time, location, link

3. Testing:
   - First test: Does browser launch? (might fail without X11)
   - Second test: Do events load after JS renders?
   - Check if Cheerio selectors match actual HTML structure
```

#### MLH Scraper (40 minutes)
```
1. Understanding MLH API:
   - MLH publishes JSON API
   - No browser needed, just HTTP
   - Fastest of all scrapers

2. Implementation:
   - Fetch from MLH API endpoint
   - Parse JSON response
   - Filter by date (upcoming events)
   - Extract event details

3. Testing:
   - Check API returns valid JSON
   - Verify date filtering works
   - Count events returned
```

**Common errors in this phase:**

| Error | Cause | Fix |
|-------|-------|-----|
| `Error: Failed to launch Chromium` | Playwright can't start browser | Install: `sudo apt install chromium-browser` |
| `Cannot find module 'cheerio'` | Dependency not installed | Run: `pnpm install cheerio` |
| `TypeError: events is undefined` | RSS parsing failed | Add try-catch, log error |
| `30 events found, but all duplicates` | Dedup threshold too high | Lower threshold from 95% to 85% |
| `Timeout waiting for events to load` | JS rendering too slow | Increase timeout from 5s to 10s |

---

### PHASE 4: Aggregation Engine (1.5 hours)

**What happens:**

```
convex/actions.ts - Main orchestrator

Step 1: Create aggregateAllEvents Action
└─ This is a Convex Action (not a Mutation)
   Actions can: call external APIs, run long operations, call mutations
   Perfect for running 3 scrapers in parallel

Step 2: Run scrapers in parallel
└─ const [devpost, luma, mlh] = await Promise.all([
     scrapeDevpost(),
     scrapeLuma(),
     scrapeMLH()
   ])
   
   Benefits:
   ✓ If all run sequentially: 3s + 3s + 3s = 9s total
   ✓ If all run parallel: max(3s, 3s, 3s) = 3s total
   ✓ Actual: 600ms (mock data) to 3-5s (real APIs)

Step 3: Combine results
└─ allEvents = [...devpost, ...luma, ...mlh]
   
   Example:
   - Devpost: 28 events
   - Luma: 32 events
   - MLH: 25 events
   - Total: 85 raw events

Step 4: Deduplication
└─ For each event, check if already seen:
   if (isDuplicate(event, existing, 85%)) {
     skip it (it's a duplicate)
   } else {
     add to results
   }
   
   Example:
   - 85 raw events
   - 5 duplicates removed
   - 80 unique events

Step 5: Store & return
└─ Map events to database format
└─ Log run stats (found, saved, dupes, time)
└─ Return results to frontend
```

**The isDuplicate function logic:**
```
isDuplicate(event1, event2, threshold=85):
  1. If both have exact same title + from same source:
     YES, it's a duplicate ✓
  
  2. If titles are >= 85% similar AND dates within 2 days:
     Probably same event from different source ✓
     YES, it's a duplicate
  
  3. Otherwise:
     Different events ✗
     NO, keep both
```

**Example duplicates detected:**
- "HackMIT 2026" vs "Hack MIT 2026" (95% similar)
- "Web3 Summit SF" vs "Web3 Summit San Francisco" (93% similar)
- Same event found on both Luma and Devpost (100% match)

**Example false negatives (missed duplicates):**
- "AI Hackathon" vs "Artificial Intelligence Hackathon" (85% match but >2 days apart)
- Event date changed between scrapes (99% similar but 5 days apart)

---

### PHASE 5: Frontend UI (1.5 hours)

**Components created:**

#### app/page.tsx (Main Dashboard)
```
┌─────────────────────────────────────────┐
│  Tech Events Aggregator                 │
│  Prototype - Fetch and view events      │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│ Run Event Aggregator                    │
│ Fetch events from Devpost, Luma, MLH    │
│                     [Start Scraper] btn  │
│                                         │
│ Last Run Results:                       │
│ ┌───────┬────────┬──────────┬────────┐ │
│ │ Total │ Saved  │ Dupes    │ Time   │ │
│ │  8    │   8    │    0     │ 611ms  │ │
│ └───────┴────────┴──────────┴────────┘ │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│ Events (8)  |  Scraper Logs             │
│                                         │
│ [Events table shown below]               │
└─────────────────────────────────────────┘
```

#### components/EventsTable.tsx
```
Displays all events in a table format:

Title          | Date       | Type        | Source
───────────────┼────────────┼─────────────┼──────
TechCrunch...  | 2026-09-01 | Conference  | other
HackMIT 2026   | 2026-09-17 | Hackathon   | mlh
Web3 Summit    | 2026-10-15 | Conference  | luma
...
```

#### components/Stats.tsx
```
Shows metrics dashboard:

Total Events: 8
By Source:
  - Devpost: 1
  - Luma: 4  
  - MLH: 3

By Type:
  - Hackathon: 2
  - Conference: 5
  - Meetup: 1
```

#### components/ScraperLogs.tsx
```
Shows timeline of all scraper runs:

Run ID        | Time       | Status     | Events
──────────────┼────────────┼────────────┼────────
run_1234567   | 5 min ago  | ✓ Success  | 8 saved
run_1234500   | 2h ago     | ✓ Success  | 8 saved
run_1234400   | 1d ago     | ✓ Success  | 0 saved
```

**Real-time synchronization:**
```
Frontend uses Convex hooks:

useQuery(api.mutations.getEventCount)
  ↓
  Automatically re-runs when DB changes
  ↓
  Stats component updates in real-time
```

---

### PHASE 6: Testing & Debugging (1 hour)

**Testing checklist:**

```
□ Setup phase
  □ pnpm install completes
  □ convex init creates files
  □ No TypeScript errors after pnpm dev

□ Schema phase
  □ Schema compiles without errors
  □ Mutations are type-safe
  □ Generated types exist in _generated/

□ Scraper phase
  □ Devpost scraper: returns 25+ events
  □ Luma scraper: returns 25+ events (or errors)
  □ MLH scraper: returns 25+ events (or errors)
  □ Each scraper logs to console

□ Aggregation phase
  □ Promise.all() runs all scrapers
  □ Deduplication removes duplicates
  □ Results logged to console

□ UI phase
  □ Dashboard loads without errors
  □ "Start Scraper" button is clickable
  □ Results display after click
  □ Stats show correct numbers
  □ Events table displays (or shows "no events")

□ Full integration
  □ Click button → scraper runs → results show
  □ Execution time shows (< 1s for mock, 1-5s for real)
  □ No console errors
  □ UI is responsive on mobile/desktop
```

**Debugging commands:**

```bash
# Check if Convex is running
curl http://localhost:3210

# Check if Next.js is running
curl http://localhost:3000

# View Convex logs
tail -f /tmp/convex.log

# Check TypeScript errors
pnpm tsc --noEmit

# Kill stuck processes
pkill -f "pnpm dev"
pkill -f "node"

# Restart everything
pkill -f "pnpm"
sleep 2
pnpm exec convex dev &
sleep 3
pnpm dev
```

---

## Common Issues & Solutions

### Issue 1: Module not found '@/convex/_generated/api'

**Solution:**
```bash
# Regenerate Convex types
pnpm exec convex dev --once

# If still failing, restart both servers
pkill -f pnpm
sleep 2
pnpm exec convex dev &
sleep 3
pnpm dev
```

### Issue 2: "Start Scraper" button does nothing

**Solution:**
```
Check browser console:
1. Press F12 to open DevTools
2. Go to Console tab
3. Look for red errors
4. Common error: "api.actions.aggregateAllEvents is undefined"
   → Make sure you're using useAction(), not useMutation()
```

### Issue 3: 0 events found, no errors

**Solution:**
- Mock data should trigger automatically
- Check Convex logs: `tail -f /tmp/convex.log`
- If scrapers ran but returned 0, that's expected (network access)
- Mock data fallback should activate

### Issue 4: Luma scraper hangs / times out

**Solution:**
```bash
# Playwright needs browser binary installed
# On Linux:
sudo apt-get install chromium-browser

# On Mac:
# Already included with Playwright

# Try increasing timeout in scrapeLuma.ts:
await page.waitForSelector('.event-card', { timeout: 30000 }) // 30s
```

### Issue 5: "Cannot read property 'title' of undefined"

**Solution:**
- Scraper parsed empty data
- Check scraper logic for parsing errors
- Add null checks: `if (event && event.title)`
- Log raw HTML/JSON to debug

---

## Key Takeaways for Hackathon Day

1. **Test with mock data first** - Validates entire pipeline without network
2. **Keep Convex + Next.js running together** - They depend on each other
3. **Monitor memory usage** - Playwright can leak memory if not closed properly
4. **Deduplication threshold matters** - Start conservative (90%), lower if needed
5. **Pagination is important** - Don't load all 500+ events at once
6. **Real-time sync is powerful** - One click updates everything instantly
7. **Error boundaries help** - One scraper failing shouldn't crash entire app
