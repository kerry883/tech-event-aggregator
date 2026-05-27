'use client'

import { useQuery } from 'convex/react'
import { api } from '@/convex/_generated/api'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

export function EventsTable() {
  const result = useQuery(api.mutations.getAllEvents, {
    limit: 100,
    offset: 0,
  })

  const events = result?.events || []

  if (!result) {
    return (
      <div className="border border-border rounded-lg p-8 text-center">
        <p className="text-muted-foreground">Loading events...</p>
      </div>
    )
  }

  if (events.length === 0) {
    return (
      <div className="border border-border rounded-lg p-8 text-center">
        <p className="text-muted-foreground mb-4">No events found. Run the scraper to fetch events.</p>
      </div>
    )
  }

  return (
    <div className="border border-border rounded-lg overflow-hidden">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead className="w-[250px]">Event Title</TableHead>
            <TableHead>Type</TableHead>
            <TableHead>Date</TableHead>
            <TableHead>Source</TableHead>
            <TableHead>Location</TableHead>
            <TableHead className="text-right">Action</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {events.map((event) => (
            <TableRow key={event._id}>
              <TableCell className="font-medium max-w-[250px] truncate">
                {event.title}
              </TableCell>
              <TableCell>
                <Badge variant="outline" className="capitalize">
                  {event.eventType}
                </Badge>
              </TableCell>
              <TableCell className="text-sm">
                {new Date(event.startDate).toLocaleDateString()}
              </TableCell>
              <TableCell>
                <Badge className="capitalize">{event.source}</Badge>
              </TableCell>
              <TableCell className="text-sm">
                {event.city || 'Online'}
              </TableCell>
              <TableCell className="text-right">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => window.open(event.url, '_blank')}
                >
                  View
                </Button>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
      <div className="px-6 py-4 border-t border-border text-sm text-muted-foreground">
        Showing {events.length} of {result.total} events
      </div>
    </div>
  )
}
