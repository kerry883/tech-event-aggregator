'use client'

import { useState } from 'react'
import { useAction, useQuery } from 'convex/react'
import { api } from '@/convex/_generated/api'
import { EventsTable } from '@/components/EventsTable'
import { ScraperLogs } from '@/components/ScraperLogs'
import { Stats } from '@/components/Stats'
import { Button } from '@/components/ui/button'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

export default function Dashboard() {
  const [isScraperRunning, setIsScraperRunning] = useState(false)
  const [scraperResult, setScraperResult] = useState<any>(null)

  const aggregateEvents = useAction(api.actions.aggregateAllEvents)
  const stats = useQuery(api.mutations.getEventCount)
  const logs = useQuery(api.mutations.getScraperLogs)

  const handleRunScraper = async () => {
    setIsScraperRunning(true)
    try {
      const result = await aggregateEvents({})
      setScraperResult(result)
      console.log('[v0] Scraper result:', result)
    } catch (error) {
      console.error('[v0] Scraper error:', error)
    } finally {
      setIsScraperRunning(false)
    }
  }

  return (
    <div className="min-h-screen bg-background p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2">Tech Events Aggregator</h1>
          <p className="text-muted-foreground">Prototype - Fetch and view tech events from multiple sources</p>
        </div>

        {/* Scraper Controls */}
        <div className="bg-card border border-border rounded-lg p-6 mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-lg font-semibold mb-1">Run Event Aggregator</h2>
              <p className="text-sm text-muted-foreground">Fetch events from Devpost, Luma, and MLH</p>
            </div>
            <Button
              onClick={handleRunScraper}
              disabled={isScraperRunning}
              size="lg"
              className="gap-2"
            >
              {isScraperRunning ? (
                <>
                  <span className="inline-block animate-spin">⟳</span>
                  Running...
                </>
              ) : (
                'Start Scraper'
              )}
            </Button>
          </div>

          {/* Scraper Result */}
          {scraperResult && (
            <div className="mt-6 p-4 bg-accent/10 border border-accent rounded-lg">
              <h3 className="font-semibold text-sm mb-3">Last Run Results:</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <p className="text-xs text-muted-foreground">Total Found</p>
                  <p className="text-2xl font-bold">{scraperResult.eventsFound}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Saved</p>
                  <p className="text-2xl font-bold">{scraperResult.eventsSaved}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Duplicates</p>
                  <p className="text-2xl font-bold">{scraperResult.duplicatesFound}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Time (ms)</p>
                  <p className="text-2xl font-bold">{scraperResult.executionTime}</p>
                </div>
              </div>
              <div className="mt-3 text-xs text-muted-foreground">
                Run ID: {scraperResult.runId}
              </div>
            </div>
          )}
        </div>

        {/* Stats Overview */}
        <div className="mb-6">
          <Stats stats={stats} />
        </div>

        {/* Tabs for Events and Logs */}
        <Tabs defaultValue="events" className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="events">Events ({stats?.total || 0})</TabsTrigger>
            <TabsTrigger value="logs">Scraper Logs</TabsTrigger>
          </TabsList>

          <TabsContent value="events">
            <EventsTable />
          </TabsContent>

          <TabsContent value="logs">
            <ScraperLogs logs={logs} />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
