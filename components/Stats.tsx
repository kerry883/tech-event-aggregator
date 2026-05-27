'use client'

export function Stats({ stats }: { stats: any | undefined }) {
  if (!stats) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[1, 2, 3].map((i) => (
          <div key={i} className="bg-card border border-border rounded-lg p-6">
            <p className="text-sm text-muted-foreground mb-2">Loading...</p>
            <p className="text-3xl font-bold">-</p>
          </div>
        ))}
      </div>
    )
  }

  const sources = Object.entries(stats.bySource || {}).map(([source, count]) => ({
    source,
    count: count as number,
  }))

  const types = Object.entries(stats.byType || {}).map(([type, count]) => ({
    type,
    count: count as number,
  }))

  return (
    <div className="space-y-4">
      {/* Overall Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-card border border-border rounded-lg p-6">
          <p className="text-sm text-muted-foreground mb-2">Total Events</p>
          <p className="text-3xl font-bold">{stats.total}</p>
        </div>

        <div className="bg-card border border-border rounded-lg p-6">
          <p className="text-sm text-muted-foreground mb-2">Event Sources</p>
          <p className="text-3xl font-bold">{sources.length}</p>
        </div>

        <div className="bg-card border border-border rounded-lg p-6">
          <p className="text-sm text-muted-foreground mb-2">Event Types</p>
          <p className="text-3xl font-bold">{types.length}</p>
        </div>
      </div>

      {/* Breakdown */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* By Source */}
        <div className="bg-card border border-border rounded-lg p-6">
          <h3 className="font-semibold mb-4">By Source</h3>
          <div className="space-y-2">
            {sources.length > 0 ? (
              sources.map(({ source, count }) => (
                <div key={source} className="flex justify-between items-center">
                  <span className="text-sm capitalize">{source}</span>
                  <span className="font-semibold">{count}</span>
                </div>
              ))
            ) : (
              <p className="text-xs text-muted-foreground">No data yet</p>
            )}
          </div>
        </div>

        {/* By Type */}
        <div className="bg-card border border-border rounded-lg p-6">
          <h3 className="font-semibold mb-4">By Type</h3>
          <div className="space-y-2">
            {types.length > 0 ? (
              types.map(({ type, count }) => (
                <div key={type} className="flex justify-between items-center">
                  <span className="text-sm capitalize">{type}</span>
                  <span className="font-semibold">{count}</span>
                </div>
              ))
            ) : (
              <p className="text-xs text-muted-foreground">No data yet</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
