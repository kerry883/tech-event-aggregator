'use client'

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'

export function ScraperLogs({ logs }: { logs: any[] | undefined }) {
  if (!logs) {
    return (
      <div className="border border-border rounded-lg p-8 text-center">
        <p className="text-muted-foreground">Loading logs...</p>
      </div>
    )
  }

  if (logs.length === 0) {
    return (
      <div className="border border-border rounded-lg p-8 text-center">
        <p className="text-muted-foreground">No scraper logs yet.</p>
      </div>
    )
  }

  return (
    <div className="border border-border rounded-lg overflow-hidden">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Run ID</TableHead>
            <TableHead>Source</TableHead>
            <TableHead>Status</TableHead>
            <TableHead>Found</TableHead>
            <TableHead>Saved</TableHead>
            <TableHead>Duplicates</TableHead>
            <TableHead>Time (ms)</TableHead>
            <TableHead>Started</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {logs.map((log) => (
            <TableRow key={log._id}>
              <TableCell className="font-mono text-xs">{log.runId.slice(-8)}</TableCell>
              <TableCell className="capitalize">{log.source}</TableCell>
              <TableCell>
                <Badge
                  variant={log.status === 'completed' ? 'default' : 'destructive'}
                  className="capitalize"
                >
                  {log.status}
                </Badge>
              </TableCell>
              <TableCell>{log.eventsFound}</TableCell>
              <TableCell>{log.eventsSaved}</TableCell>
              <TableCell>{log.duplicatesFound}</TableCell>
              <TableCell>{log.executionTime}</TableCell>
              <TableCell className="text-xs text-muted-foreground">
                {new Date(log.startedAt).toLocaleTimeString()}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}
