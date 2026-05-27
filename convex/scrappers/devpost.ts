import { RawEvent, normalizeEvent, extractCity } from "../scraperUtils";

// Devpost RSS parser - fetches hackathon events from Devpost API
export async function scrapeDevpost(): Promise<RawEvent[]> {
  const events: RawEvent[] = [];

  try {
    // Devpost API endpoint for upcoming hackathons
    const response = await fetch("https://www.devpost.com/api/hackathons?status=upcoming&per_page=50", {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
      },
    });

    if (!response.ok) {
      console.error(`[Devpost] Failed to fetch: ${response.statusText}`);
      return events;
    }

    const html = await response.text();

    // Parse hackathons from HTML - look for JSON in script tags
    const jsonMatch = html.match(/"hackathons":\s*(\[[\s\S]*?\])/);
    if (jsonMatch) {
      try {
        const hackathons = JSON.parse(jsonMatch[1]);
        if (Array.isArray(hackathons)) {
          for (const h of hackathons.slice(0, 25)) {
            const event: RawEvent = {
              title: h.title || h.name || "Untitled Hackathon",
              description: h.description || h.tagline || "",
              startDate: h.starts_at || new Date().toISOString(),
              endDate: h.ends_at || undefined,
              location: h.location || h.city || "Online",
              city: extractCity(h.location || h.city || "") || "Online",
              country: h.country || undefined,
              eventType: "hackathon",
              url: h.url || `https://www.devpost.com/software/hackathons/${h.id}`,
              source: "devpost",
              sourceEventId: h.id?.toString() || undefined,
              imageUrl: h.banner_url || h.logo_url || undefined,
              registrationUrl: h.url || undefined,
              isOnline: h.online || false,
              isFree: true,
              prize: h.prize_money ? `$${h.prize_money}` : undefined,
              organizer: h.organizer_name || "Devpost",
              tags: ["hackathon", "programming"],
            };
            events.push(normalizeEvent(event));
          }
        }
      } catch {
        console.error("[Devpost] Failed to parse JSON from HTML");
      }
    }

    // Fallback: parse from RSS feed
    if (events.length === 0) {
      const rssResponse = await fetch("https://www.devpost.com/hackathons.rss");
      const rssText = await rssResponse.text();

      // Simple RSS parser (without external library)
      const itemRegex = /<item>([\s\S]*?)<\/item>/g;
      let match;

      while ((match = itemRegex.exec(rssText)) !== null) {
        const item = match[1];

        const titleMatch = /<title>([\s\S]*?)<\/title>/.exec(item);
        const linkMatch = /<link>([\s\S]*?)<\/link>/.exec(item);
        const descMatch = /<description>([\s\S]*?)<\/description>/.exec(item);
        const pubDateMatch = /<pubDate>([\s\S]*?)<\/pubDate>/.exec(item);

        if (titleMatch) {
          const event: RawEvent = {
            title: titleMatch[1].trim(),
            description: descMatch ? descMatch[1].trim() : "",
            startDate: pubDateMatch ? new Date(pubDateMatch[1]).toISOString() : new Date().toISOString(),
            eventType: "hackathon",
            url: linkMatch ? linkMatch[1].trim() : "https://www.devpost.com",
            source: "devpost",
            isOnline: false,
            isFree: true,
            organizer: "Devpost",
            tags: ["hackathon", "programming"],
          };
          events.push(normalizeEvent(event));

          if (events.length >= 25) break;
        }
      }
    }
  } catch (error) {
    console.error("[Devpost] Scraper error:", error);
  }

  return events;
}
