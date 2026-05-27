import { RawEvent, normalizeEvent, extractCity } from "../scraperUtils";

// MLH (Major League Hacking) - fetches from their public season data
export async function scrapeMLH(): Promise<RawEvent[]> {
  const events: RawEvent[] = [];

  try {
    // MLH publishes their schedule as JSON
    const response = await fetch("https://api.mlh.io/v3/events?sort=date", {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
      },
    });

    if (response.ok) {
      const data = await response.json();
      if (data && Array.isArray(data.data || data)) {
        const hackathons = data.data || data;
        for (const h of hackathons.slice(0, 25)) {
          const event: RawEvent = {
            title: h.name || h.title || "MLH Event",
            description: h.description || h.tagline || "",
            startDate: h.start_date || h.starts_at || new Date().toISOString(),
            endDate: h.end_date || h.ends_at || undefined,
            location: h.location || h.city || "Online",
            city: h.city || extractCity(h.location || "") || "Online",
            country: h.country || undefined,
            eventType: "hackathon",
            url: h.url || h.website || `https://mlh.io/seasons/2024/events`,
            source: "mlh",
            sourceEventId: h.id?.toString() || h.slug || undefined,
            imageUrl: h.banner_url || h.logo_url || undefined,
            registrationUrl: h.registration_url || h.url || undefined,
            isOnline: h.online || h.is_online || false,
            isFree: true,
            organizer: "MLH",
            tags: ["hackathon", "mlh", "programming"],
          };
          events.push(normalizeEvent(event));
        }
      }
    }

    // Fallback: scrape from MLH event listing page
    if (events.length === 0) {
      const pageResponse = await fetch("https://mlh.io/seasons/2024/events", {
        headers: {
          "User-Agent":
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        },
      });

      if (pageResponse.ok) {
        const html = await pageResponse.text();

        // Extract event JSON from page (MLH typically embeds it)
        const scriptMatch = html.match(/<script[^>]*>[\s\S]*?"events":\s*(\[[\s\S]*?\])/);
        if (scriptMatch) {
          try {
            const eventsList = JSON.parse(scriptMatch[1]);
            for (const h of eventsList.slice(0, 25)) {
              const event: RawEvent = {
                title: h.name || h.title || "MLH Event",
                description: h.description || "",
                startDate: h.start_date || new Date().toISOString(),
                eventType: "hackathon",
                url: h.url || "https://mlh.io",
                source: "mlh",
                sourceEventId: h.id?.toString(),
                registrationUrl: h.registration_url,
                isFree: true,
                organizer: "MLH",
                tags: ["hackathon", "mlh"],
              };
              events.push(normalizeEvent(event));
            }
          } catch {
            console.error("[MLH] Failed to parse events JSON");
          }
        }
      }
    }
  } catch (error) {
    console.error("[MLH] Scraper error:", error);
  }

  return events;
}
