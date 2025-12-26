'use client'

import { useState, useCallback } from 'react'
import TicketList from '@/modules/tickets/components/TicketList'
import TicketFilters from '@/modules/tickets/components/TicketFilters'
import { TicketFilters as ITicketFilters, TicketSort } from '@/modules/tickets/types'

// DSA: Main tickets page with cursor pagination and optimistic updates
export default function EmployeeTicketsPage() {
  // DSA: Local state for filters/sort (triggers new cursor-based fetch)
  const [filters, setFilters] = useState<ITicketFilters>({})
  const [sort, setSort] = useState<TicketSort>({
    field: 'created_at',
    direction: 'desc'
  })
  
  // DSA: Memoized callbacks to prevent unnecessary re-renders
  const handleFiltersChange = useCallback((newFilters: ITicketFilters) => {
    setFilters(newFilters)
  }, [])
  
  const handleSortChange = useCallback((newSort: TicketSort) => {
    setSort(newSort)
  }, [])
  
  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">My Tickets</h1>
        <p className="text-gray-600">
          High-performance ticket management with cursor pagination
        </p>
      </div>
      
      {/* Filters - triggers new cursor-based fetch */}
      <TicketFilters
        filters={filters}
        sort={sort}
        onFiltersChange={handleFiltersChange}
        onSortChange={handleSortChange}
      />
      
      {/* Ticket List - Map-based store with infinite scroll */}
      <TicketList
        filters={filters}
        sort={sort}
      />
      
      {/* Performance Info (Development) */}
      {process.env.NODE_ENV === 'development' && (
        <div className="mt-8 p-4 bg-gray-50 rounded-lg text-sm text-gray-600">
          <h3 className="font-semibold mb-2">Performance Features:</h3>
          <ul className="space-y-1">
            <li>✅ Cursor-based pagination (O(log n + limit))</li>
            <li>✅ Map-based ticket storage (O(1) lookups)</li>
            <li>✅ Append-only loading (no refetch)</li>
            <li>✅ Memoized components (prevent re-renders)</li>
            <li>✅ Optimistic updates with conflict handling</li>
            <li>✅ Backend-only sorting (no JS sorting)</li>
          </ul>
        </div>
      )}
    </div>
  )
}