// Utility functions for scrapers

export interface RawEvent {
  title: string;
  description?: string;
  startDate: string;
  endDate?: string;
  location?: string;
  city?: string;
  country?: string;
  eventType: string;
  url: string;
  source: string;
  sourceEventId?: string;
  imageUrl?: string;
  registrationUrl?: string;
  isOnline?: boolean;
  isFree?: boolean;
  prize?: string;
  organizer?: string;
  tags?: string[];
}

// Levenshtein distance for deduplication
export function levenshteinDistance(a: string, b: string): number {
  const aLower = a.toLowerCase().trim();
  const bLower = b.toLowerCase().trim();

  const matrix: number[][] = [];

  for (let i = 0; i <= bLower.length; i++) {
    matrix[i] = [i];
  }

  for (let j = 0; j <= aLower.length; j++) {
    matrix[0][j] = j;
  }

  for (let i = 1; i <= bLower.length; i++) {
    for (let j = 1; j <= aLower.length; j++) {
      if (bLower[i - 1] === aLower[j - 1]) {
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

  return matrix[bLower.length][aLower.length];
}

// Calculate similarity percentage (0-100)
export function calculateSimilarity(a: string, b: string): number {
  const distance = levenshteinDistance(a, b);
  const maxLength = Math.max(a.length, b.length);
  return ((maxLength - distance) / maxLength) * 100;
}

// Check if dates are close (within N days)
export function datesAreClose(date1: string, date2: string, days: number = 2): boolean {
  try {
    const d1 = new Date(date1).getTime();
    const d2 = new Date(date2).getTime();
    const diffMs = Math.abs(d1 - d2);
    const diffDays = diffMs / (1000 * 60 * 60 * 24);
    return diffDays <= days;
  } catch {
    return false;
  }
}

// Check if event is likely a duplicate
export function isDuplicate(
  event1: RawEvent,
  event2: RawEvent,
  similarityThreshold: number = 85
): boolean {
  // Same source and same ID = duplicate
  if (event1.source === event2.source && event1.sourceEventId && event2.sourceEventId) {
    if (event1.sourceEventId === event2.sourceEventId) return true;
  }

  // Different source: check title similarity + date proximity
  if (event1.source !== event2.source) {
    const similarity = calculateSimilarity(event1.title, event2.title);
    const sameDate = datesAreClose(event1.startDate, event2.startDate, 2);
    return similarity >= similarityThreshold && sameDate;
  }

  // Same source: check exact title match
  if (event1.source === event2.source) {
    return event1.title.toLowerCase().trim() === event2.title.toLowerCase().trim();
  }

  return false;
}

// Normalize event data
export function normalizeEvent(event: RawEvent): RawEvent {
  return {
    ...event,
    title: event.title.trim(),
    description: event.description?.trim(),
    location: event.location?.trim(),
    city: event.city?.trim().toUpperCase(),
    eventType: event.eventType.toLowerCase(),
    tags: event.tags?.map((t) => t.toLowerCase()) || [],
  };
}

// Extract city from location string (simple heuristic)
export function extractCity(location: string): string | null {
  if (!location) return null;
  const parts = location.split(",");
  if (parts.length > 0) {
    return parts[parts.length - 1].trim();
  }
  return location;
}
