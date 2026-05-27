from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

def H1(t): doc.add_heading(t, level=1)
def H2(t): doc.add_heading(t, level=2)
def P(t, bold=False, italic=False):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold=bold; r.italic=italic
def BULLET(t): doc.add_paragraph(t, style='List Bullet')
def NUM(t): doc.add_paragraph(t, style='List Number')

title = doc.add_heading('Tech Events Aggregator', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub = doc.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = sub.add_run('Final Hackathon MVP Structure & Build Plan'); sr.italic=True; sr.font.size=Pt(13)
doc.add_paragraph()

H1('1. Overview')
P('This document consolidates two complementary analyses of the Tech Events Aggregator idea into a single, actionable MVP plan for hackathon day. The product solves a real and well-defined pain point: tech enthusiasts (students, developers, designers, founders) currently rely on slow, engagement-driven social media algorithms and fragmented platforms (Eventbrite, Meetup, Luma, Devpost, Instagram, X, WhatsApp groups, university boards) to discover hackathons, bootcamps, conferences, meetups, and courses. As a result, they miss time-sensitive opportunities that perfectly match their interests and location.')
P('Our app removes that dependency by aggregating events from reliable sources, ranking them by declared interest + proximity + urgency, and proactively pushing them to users.')

H1('2. Problem Analysis')
H2('2.1 Why the problem is real')
for b in [
    'Discovery is algorithm-gated; algorithms punish new users and people exploring new niches.',
    'Events are fragmented across many platforms, each requiring a separate account and feed.',
    'Social algorithms prioritize engagement, not timeliness or exact interest match.',
    'Many high-quality tech events live on niche websites or community boards that never reach the right audience.',
    'Time-sensitivity is critical: missing a hackathon registration by a week is the same as never knowing about it.',
]: BULLET(b)

H2('2.2 Nuance often missed: quality, not just quantity')
P('Even when users find events, they cannot tell which ones are worth attending (sponsor-backed vs. genuine, beginner-friendly vs. senior-only, free vs. paywalled). A great aggregator must surface signal, not just volume.')

H2('2.3 What success requires')
for b in [
    'Coverage: actually have the events users are missing.',
    'Relevance ranking: combine interest, proximity, time, and quality signals.',
    'Freshness: stale or duplicate data destroys trust quickly.',
]: BULLET(b)

H1('3. Data Acquisition Strategy')
H2('3.1 Source viability matrix')
table = doc.add_table(rows=1, cols=4)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text='Source'; hdr[1].text='Method'; hdr[2].text='Viability'; hdr[3].text='Notes'
rows = [
    ('Eventbrite','Public API (limited) / scraping','Limited','Search API was deprecated in 2020. Public event pages can still be scraped.'),
    ('Luma (lu.ma)','Scraping + sitemap','Good','Huge in tech. No public API but pages are clean, well-structured HTML.'),
    ('Meetup.com','GraphQL API','Good','Public GraphQL endpoint with rate limits; Pro API available (paid).'),
    ('Devpost (hackathons)','Scraping / RSS','Excellent','Clean structure, RSS feeds available, hackathon-relevant.'),
    ('MLH (Major League Hacking)','Public season JSON','Excellent','They publish a season JSON that lists events.'),
    ('confs.tech / dev.events','Open-source GitHub JSON','Excellent','confs.tech is a public GitHub repo; pull the JSON directly.'),
    ('Hackathon.com / HackerEarth','Scraping','Good','Predictable HTML structure.'),
    ('Ticketmaster Discovery API','Official API','Good','Catches larger tech conferences.'),
    ('University / community sites','Scraping + RSS','Good','Long tail but high-value local events.'),
    ('X (Twitter)','API v2','Not viable for hackathon','$100/month minimum tier, limited search volume.'),
    ('Instagram','Graph API','Not viable','API only works for accounts you own; scraping breaks constantly and violates ToS.'),
    ('Facebook Events','Graph API','Deprecated','Public events endpoint killed in 2018.'),
    ('WhatsApp groups','-','Not viable','No API for public group content.'),
    ('Discord servers','Bot in server','Niche','Only works in servers where the bot is installed; good for partnerships later.'),
    ('Email newsletters (TLDR, Pointer)','Forward-to-parse inbox','Creative angle','User forwards newsletter to you@yourapp.com; LLM parses events.'),
    ('Google Calendar (public ICS)','iCal URL import','Good','Some communities maintain public calendars.'),
]
for r in rows:
    row = table.add_row().cells
    for i,v in enumerate(r): row[i].text = v
doc.add_paragraph()

P('Reality check: social platforms (Instagram, Facebook, X, WhatsApp) are mostly closed off in 2026. We will not build the pitch around scraping them. The primary mix is:', italic=True)
for b in [
    'Luma + Devpost + MLH + Meetup + confs.tech (covers ~80% of tech events).',
    'Crowdsourced "Submit Event" form + organizer claim flow for the long tail.',
    'Optional: forward-to-parse inbox for newsletters as a wow feature.',
]: BULLET(b)

H2('3.2 Crowdsourced submissions')
P('Instead of scraping social posts, we let community organizers and users submit events directly through a simple form (title, date, location, description, tags, link). Submissions are verified by email and pass through a lightweight moderation queue. For the demo, we pre-seed with manually curated and confs.tech-imported events.')

H1('4. Final Tech Stack (Hackathon MVP)')
P('Optimized for speed to demo, polished UI, and a real "wow" AI moment, while staying scalable.')

H2('4.1 Frontend')
for b in [
    'Next.js 16 (App Router) - single codebase for web; can be wrapped for mobile later.',
    'Tailwind CSS + shadcn/ui - ship a polished UI fast.',
    'PWA (manifest + service worker) - installable on mobile without building native.',
    'Mapbox GL JS (or Leaflet fallback) - proximity map view.',
    'Zustand - light client state (filters, selected tags).',
]: BULLET(b)

H2('4.2 Backend')
for b in [
    'Next.js Route Handlers + Server Actions - keep it monolithic for the hackathon.',
    'Vercel Cron Jobs - schedule scrapers (every 6 hours).',
    'Inngest or Trigger.dev (optional) - for longer-running scrape jobs that exceed serverless limits.',
]: BULLET(b)

H2('4.3 Database & Storage')
for b in [
    'Supabase (Postgres) - auth, events, users, interests, RSVPs.',
    'pgvector extension - semantic embeddings for interest <-> event matching.',
    'PostGIS extension - proper geospatial proximity queries (ST_Distance, ST_DWithin).',
    'Vercel Blob or Supabase Storage - event cover images.',
]: BULLET(b)

H2('4.4 Scraping & Ingestion')
for b in [
    'Playwright - JS-rendered sites (Luma).',
    'Cheerio + native fetch - static HTML (Devpost, MLH, hackathon listing pages).',
    'rss-parser - any RSS source.',
    'Firecrawl or Apify (optional) - managed scraping with free tiers.',
]: BULLET(b)

H2('4.5 AI / Ranking (the differentiator)')
for b in [
    'Vercel AI SDK with OpenAI text-embedding-3-small - embed event descriptions and user interest profiles.',
    'pgvector cosine similarity - match user <-> event semantically.',
    'GPT-4o-mini or Claude Haiku - auto-tag events ("AI", "beginner-friendly", "in-person", "free"), summarize long descriptions, normalize messy scraped data.',
    'LLM-based deduplication - embed title+date+location, merge if similarity > 0.92.',
]: BULLET(b)

H2('4.6 Notifications')
for b in [
    'Resend - weekly "5 events for you" email digest.',
    'Web Push API - browser notifications for time-sensitive events (registration deadline in 3 days).',
    'Twilio (optional) - SMS for high-priority alerts.',
]: BULLET(b)

H2('4.7 Auth')
BULLET('Supabase Auth - Google OAuth + email magic link.')

H2('4.8 Hosting & DevOps')
for b in [
    'Frontend & backend: Vercel.',
    'Database: Supabase free tier.',
    'CI/CD: GitHub + Vercel automatic deployments.',
    'Monitoring: Sentry for scraper failures.',
]: BULLET(b)

H1('5. System Architecture')
P('High-level flow:', bold=True)
arch = (
    "Scrapers (Vercel Cron, every 6h)\n"
    "  Luma | Devpost | MLH | Meetup | confs.tech | RSS | User submissions\n"
    "                |\n"
    "                v\n"
    "Normalizer + LLM (GPT-4o-mini)\n"
    "  - auto-tag, summarize, geocode, dedupe\n"
    "                |\n"
    "                v\n"
    "Supabase Postgres (+ pgvector + PostGIS)\n"
    "                |\n"
    "       +--------+--------+\n"
    "       v                 v\n"
    "  Next.js UI         Notification Worker\n"
    "  (Feed, Map,        (digest emails,\n"
    "   Onboarding)        web push)\n"
)
pre = doc.add_paragraph(arch)
for run in pre.runs:
    run.font.name = 'Consolas'; run.font.size = Pt(10)

H2('5.1 Ranking formula')
formula = (
    "score = 0.45 * interest_similarity   (pgvector cosine)\n"
    "      + 0.25 * proximity_score        (1 / (distance_km + 1), or 1.0 if online)\n"
    "      + 0.20 * recency_urgency        (closer to event date = higher; 0 if past)\n"
    "      + 0.10 * quality_signal         (verified organizer, registrations, source trust)"
)
fp = doc.add_paragraph(formula)
for run in fp.runs:
    run.font.name = 'Consolas'; run.font.size = Pt(10)

H1('6. Core Data Model')
models = [
    ('users','id, email, name, avatar_url, home_city, home_lat, home_lng, created_at'),
    ('user_interests','user_id, tag, weight, created_at'),
    ('user_embedding','user_id, embedding vector(1536)'),
    ('events','id, source, source_id, title, description, summary, start_at, end_at, registration_deadline, venue_name, address, lat, lng, is_online, url, image_url, organizer, last_seen_at, created_at'),
    ('event_tags','event_id, tag'),
    ('event_embedding','event_id, embedding vector(1536)'),
    ('saves','user_id, event_id, created_at'),
    ('rsvps','user_id, event_id, status, created_at'),
    ('submissions','id, submitted_by, payload jsonb, status, reviewed_at'),
]
t = doc.add_table(rows=1, cols=2); t.style='Light Grid Accent 1'
t.rows[0].cells[0].text='Table'; t.rows[0].cells[1].text='Columns'
for n,c in models:
    row = t.add_row().cells; row[0].text=n; row[1].text=c
doc.add_paragraph()

H1('7. Gaps, Risks & Mitigations')
gaps = [
    ('Cold start (no events on day 1)','Pre-seed with confs.tech JSON + manually import 200 curated events before demo.'),
    ('Incomplete coverage (events only on socials)','Crowdsourced "Submit Event" form + organizer claim flow + "missing event?" report button.'),
    ('Duplicate events from multiple sources','LLM dedupe: embed title+date+location, merge if cosine similarity > 0.92. Fuzzy fallback with Fuse.js.'),
    ('Stale or past events','Track last_seen_at; auto-archive after 2 missed scrape cycles AND end_at in the past.'),
    ('Scrapers breaking when HTML changes','Wrap each scraper in try/catch, log to Sentry, fall back to last-known-good cache.'),
    ('Spam or fake submissions','Email verification + lightweight moderation queue (admin approves before publish).'),
    ('Missing geodata','Mapbox geocoding API at ingestion; fallback to city-level matching when no lat/lng.'),
    ('Empty feed for niche interests','Always render a "you might also like" row using broader parent tags.'),
    ('User privacy','Ask permission for location; store only city-level by default; allow manual override.'),
    ('Cold-start onboarding fatigue','Pick 5 of 30 curated tags, then refine via implicit signals (clicks, saves, RSVPs).'),
    ('Trust ("is this event real?")','Show source badge (from Devpost, from Luma), link back to original.'),
    ('Online vs in-person confusion','Treat as a first-class filter, not just a tag.'),
    ('ToS / legal on scraping','Respect robots.txt, rate-limit, attribute sources, link back. For production, pursue partnerships.'),
    ('API rate limits','Cache responses in Postgres, run on cron with backoff, rotate keys where allowed.'),
]
gt = doc.add_table(rows=1, cols=2); gt.style='Light Grid Accent 1'
gt.rows[0].cells[0].text='Gap / Risk'; gt.rows[0].cells[1].text='Mitigation'
for g,m in gaps:
    row = gt.add_row().cells; row[0].text=g; row[1].text=m
doc.add_paragraph()

H1('8. Extra Features That Make It Stand Out')
for n in [
    'Calendar export - one-click "Add to Google Calendar / .ics download". Easy build, big UX win.',
    'Friend / cohort layer - "3 people from your university are going" drives retention more than pure algorithms.',
    'Past event history - let users log attended events; useful for resumes and recommendations.',
    'Organizer side - let organizers claim/post events directly. Future monetization via featured listings.',
    'Telegram / WhatsApp digest bot - push (not pull) opt-in daily digest. High engagement in African and Asian markets.',
    'Offline-first PWA - cached feed for low-bandwidth regions; real differentiator.',
    'Deadline tracking - track registration deadline separately from event date (critical for hackathons).',
    'Networking layer - opt-in "who else is going" + per-event chat board.',
    'Smart notifications - push when a high-match event is added; respect quiet hours.',
    'Skill-based filtering - beginner / intermediate / advanced level tags.',
    'Polished dark mode UI - meaningful for hackathon judging.',
    'Collaborative filtering (stretch) - "people who attended X also attended Y" once RSVP data accumulates.',
]: NUM(n)

H1('9. Hackathon-Day MVP Scope')
P('Cut ruthlessly. For demo day we ship exactly this:', bold=True)
for n in [
    'Onboarding - pick interests (tag chips) + location (geolocation or manual city).',
    'Personalized feed - ranked list using the formula in Section 5.1.',
    'Map view - events near you, powered by Mapbox + PostGIS.',
    'Event detail page - description, tags, source badge, "Add to Calendar", "Save", link to source.',
    'One scraper that works really well - Devpost (clean, hackathon-relevant, demo-friendly) + import confs.tech JSON for breadth + Eventbrite/Meetup API where available.',
    'Crowdsourced submissions - simple form behind email verification.',
    'One AI feature - semantic interest matching with pgvector + GPT-4o-mini auto-tagging at ingestion.',
    'Email digest - weekly "5 events for you" via Resend (set up once, runs forever).',
    'Auth - Supabase Auth with Google + email magic link.',
    'Polished, responsive UI with dark mode (shadcn/ui + Tailwind).',
]: NUM(n)
P('Explicitly out of scope for v1:', bold=True)
for b in [
    'Native mobile builds (PWA covers this).',
    'Full social / friends layer.',
    'Organizer dashboard with analytics.',
    'Payments / featured listings.',
    'X / Instagram / WhatsApp scraping.',
    'Collaborative-filtering recommender (needs data we do not yet have).',
]: BULLET(b)

H1('10. Hackathon Day Build Order')
for n in [
    'Hour 0-2: Repo setup, Next.js 16 + Tailwind + shadcn/ui, Supabase project, schema migration (users, events, embeddings, PostGIS, pgvector).',
    'Hour 2-4: Supabase Auth (Google + magic link). Onboarding flow with tag picker and location capture.',
    'Hour 4-7: Devpost scraper + confs.tech importer + normalizer with GPT-4o-mini auto-tagging. Seed 200+ events.',
    'Hour 7-10: Feed page with ranking query (interest similarity + proximity + urgency). Event detail page. "Save" and "Add to Calendar".',
    'Hour 10-13: Map view with Mapbox + clustering. Filters (online/in-person, free/paid, level).',
    'Hour 13-15: Crowdsourced "Submit Event" form + admin moderation page.',
    'Hour 15-17: Resend weekly digest cron. Web push for deadline alerts.',
    'Hour 17-19: Polish - dark mode, empty states, loading skeletons, mobile QA.',
    'Hour 19-22: Demo content prep, screenshots, pitch deck, dry runs.',
    'Hour 22-24: Buffer for bugs and final deploy to Vercel.',
]: NUM(n)

H1('11. Final Verdict')
P('The idea solves a genuine, well-defined problem in a focused way. By combining declarative interest matching with proactive aggregation from multiple reliable sources (Luma, Devpost, MLH, Meetup, confs.tech) and adding a real AI ranking layer (pgvector + LLM auto-tagging), the app removes the dependency on slow social media algorithms and the friction of monitoring a dozen platforms.')
P('The chosen stack - Next.js 16, Supabase (Postgres + pgvector + PostGIS), Vercel cron scrapers, Vercel AI SDK, Mapbox, Resend - lets a small team ship a working, polished prototype with real data in a single hackathon, while leaving a clean upgrade path to a production product.')

out = '/vercel/share/v0-project/public/Tech-Events-Aggregator-MVP.docx'
os.makedirs(os.path.dirname(out), exist_ok=True)
doc.save(out)
print('Saved:', out)
