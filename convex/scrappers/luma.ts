import { RawEvent, normalizeEvent, extractCity } from "../scraperUtils";

// Luma - web scraper for tech events (lu.ma)
export async function scrapeLuma(): Promise<RawEvent[]> {
  const events: RawEvent[] = [];

  try {
    // Luma has a search API endpoint
    const response = await fetch("https://lu.ma/api/8/events/search", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "User-Agent":
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
      },
      body: JSON.stringify({
        search: "tech hackathon",
        size: 50,
        from: 0,
      }),
    });

    if (response.ok) {
      const data = await response.json();
      if (data && data.entries && Array.isArray(data.entries)) {
        for (const e of data.entries.slice(0, 25)) {
          const event = e.event || e;
          const eventUrl = `https://lu.ma/event/${event.url || event.id}`;

          const eventData: RawEvent = {
            title: event.name || event.title || "Luma Event",
            description: event.description || event.tagline || "",
            startDate: event.start_at || event.starts_at || new Date().toISOString(),
            endDate: event.end_at || event.ends_at || undefined,
            location: event.location_title || event.location || "Online",
            city: extractCity(event.location_title || event.location || "") || event.city || "Online",
            country: event.country || undefined,
            eventType: event.event_type || "conference",
            url: eventUrl,
            source: "luma",
            sourceEventId: event.id || event.url,
            imageUrl: event.cover_url || event.image_url || undefined,
            registrationUrl: eventUrl,
            isOnline: event.is_online || event.online || false,
            isFree: !event.has_paid_tickets || false,
            organizer: event.organizer_name || event.organizer || "Luma",
            tags: ["tech", "event", event.event_type || "conference"].filter(Boolean),
            latitude: event.location_latitude || undefined,
            longitude: event.location_longitude || undefined,
          };

          events.push(normalizeEvent(eventData));
        }
      }
    }

    // Fallback: Scrape from Luma discover page
    if (events.length < 15) {
      const discoverResponse = await fetch("https://lu.ma/discover", {
        headers: {
          "User-Agent":
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        },
      });

      if (discoverResponse.ok) {
        const html = await discoverResponse.text();

        // Extract embedded JSON from page
        const scriptMatch = html.match(/<script[^>]*id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/);
        if (scriptMatch) {
          try {
            const jsonData = JSON.parse(scriptMatch[1]);
            const eventsList = extractFromNextData(jsonData);

            for (const e of eventsList.slice(0, 15)) {
              const eventUrl = `https://lu.ma/event/${e.id}`;
              const eventData: RawEvent = {
                title: e.name || "Luma Event",
                description: e.description || "",
                startDate: e.start_at || new Date().toISOString(),
                location: e.location_title || "Online",
                city: e.city || "Online",
                eventType: e.event_type || "conference",
                url: eventUrl,
                source: "luma",
                sourceEventId: e.id,
                imageUrl: e.cover_url,
                registrationUrl: eventUrl,
                isFree: !e.has_paid_tickets,
                organizer: e.organizer_name || "Luma",
                tags: ["tech", "event"],
              };

              events.push(normalizeEvent(eventData));
            }
          } catch {
            console.error("[Luma] Failed to parse Next.js data");
          }
        }
      }
    }
  } catch (error) {
    console.error("[Luma] Scraper error:", error);
  }

  return events;
}

// Helper to extract events from Next.js hydration data
function extractFromNextData(data: any): any[] {
  const events: any[] = [];

  const recursiveExtract = (obj: any) => {
    if (Array.isArray(obj)) {
      for (const item of obj) {
        if (item && typeof item === "object") {
          if (item.name && item.start_at && item.id) {
            events.push(item);
          }
          recursiveExtract(item);
        }
      }
    } else if (obj && typeof obj === "object") {
      for (const key in obj) {
        recursiveExtract(obj[key]);
      }
    }
  };

  recursiveExtract(data);
  return events;
}
