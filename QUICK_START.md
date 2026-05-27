# Quick Start Card - Copy & Paste

## 30-Second Setup

```bash
# 1. Clone/download project
cd tech-events-aggregator

# 2. Install
pnpm install

# 3. Initialize
pnpm exec convex init

# 4. Terminal 1: Start Convex backend
pnpm exec convex dev

# 5. Terminal 2: Start Next.js frontend
pnpm dev

# 6. Open browser
open http://localhost:3000
```

## Common Commands

```bash
# Restart everything
pkill -f pnpm && sleep 2 && pnpm exec convex dev & sleep 3 && pnpm dev

# Check Convex logs
tail -f /tmp/convex.log

# Check Next.js errors
curl -s http://localhost:3000 | head -20

# Regenerate types
pnpm exec convex dev --once

# Run TypeScript check
pnpm tsc --noEmit
```

## File Map

```
Frontend:
  app/page.tsx ..................... Main dashboard
  components/EventsTable.tsx ....... Events display
  components/Stats.tsx ............ Metrics
  
Backend:
  convex/schema.ts ............... Database structure
  convex/mutations.ts .......... Save/query operations
  convex/actions.ts .......... Aggregation orchestrator
  
Scrapers:
  convex/scrappers/devpost.ts ... RSS parser
  convex/scrappers/luma.ts ...... Browser scraper
  convex/scrappers/mlh.ts ....... API scraper
  convex/scraperUtils.ts ....... Dedup logic
  
Config:
  package.json ................. Dependencies
  next.config.mjs ............ Next.js config
  tsconfig.json ............ TypeScript config
```

## Debug: When Things Break

### Page won't load
```bash
✓ Is Convex running? (pnpm exec convex dev)
✓ Is Next.js running? (pnpm dev)
✓ Try: pkill -f pnpm && restart both
```

### "Module not found" error
```bash
✓ pnpm exec convex dev --once
✓ Restart Next.js dev server
```

### "Start Scraper" does nothing
```bash
✓ Open browser DevTools (F12)
✓ Check Console for errors
✓ Look for: "api.actions not defined"
✓ Verify: page.tsx uses useAction() not useMutation()
```

### 0 events show but no errors
```bash
✓ Normal! Mock data fallback activated
✓ Scrapers couldn't reach external APIs
✓ Deduplication still works (shows 8 mock events)
```

## Performance Checklist

- [ ] Scraper completes in < 1s (mock) or < 5s (real)
- [ ] UI updates immediately after scraper
- [ ] No console errors
- [ ] Memory stable (doesn't grow after multiple runs)
- [ ] Browser tab doesn't freeze

## Before Hackathon Day

- [ ] Test with 100+ mock events
- [ ] Verify all 3 scrapers work
- [ ] Check deduplication accuracy manually
- [ ] Ensure database persistence works
- [ ] Set up authentication flow
- [ ] Test with real API credentials

---

## Challenges Reference

| Challenge | Error | Solution |
|-----------|-------|----------|
| Network blocked | ENOTFOUND mlh.io | Mock data fallback ✓ |
| Type mismatch | Cannot read property 'title' | Check field mapping |
| Duplicate issue | Missed real duplicates | Adjust threshold % |
| Slow scraper | Timeout after 5s | Increase timeout |
| Memory leak | Process grows | Close Playwright ✓ |
| DB not saving | Insert fails | Skip save in local ✓ |

---

## Success Indicators

✅ Dashboard loads  
✅ "Start Scraper" button works  
✅ 8 events appear (or more with real APIs)  
✅ Execution time shows (600ms+)  
✅ No red errors in console  
✅ Deduplication removes duplicates correctly  
✅ Statistics update in real-time  

---

## Next: Connect Real Data

When you have API access:

1. **MLH API**: Add API key to `.env.local`
   ```
   MLH_API_KEY=your_key_here
   ```

2. **Luma Scraping**: May need IP whitelist

3. **Devpost RSS**: Already public, just ensure network access

4. **Database**: Uncomment insertEvent() calls in actions.ts

5. **Test**: Run scraper, verify 50-100 real events save

---

Stay in touch for debugging! Save this card for reference.
