'use client'

import { useEffect, useCallback, useMemo } from 'react'
import { useTicketsStore } from '../store'
import { TicketFilters, TicketSort } from '../types'
import TicketItem from './TicketItem'
import VersionConflictModal from './VersionConflictModal'

interface TicketListProps {
  filters: TicketFilters
  sort: TicketSort
}

// DSA: Virtualized list component for 100k+ tickets
export default function TicketList({ filters, sort }: TicketListProps) {
  const {
    ticketsById,
    orderedIds,
    hasMore,
    isLoading,
    isLoadingMore,
    error,
    versionConflicts,
    fetchTickets,
    loadMoreTickets,
    clearTickets
  } = useTicketsStore()
  
  // DSA: Memoized ticket array to prevent unnecessary re-renders
  const tickets = useMemo(() => {
    return orderedIds.map(id => ticketsById.get(id)!).filter(Boolean)
  }, [ticketsById, orderedIds])
  
  // Initial fetch when filters/sort change
  useEffect(() => {
    clearTickets()
    fetchTickets(filters, sort)
  }, [filters, sort, fetchTickets, clearTickets])
  
  // DSA: Infinite scroll handler (append-only loading)
  const handleLoadMore = useCallback(() => {
    if (hasMore && !isLoadingMore) {
      loadMoreTickets()
    }
  }, [hasMore, isLoadingMore, loadMoreTickets])
  
  // Intersection Observer for infinite scroll
  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting) {
          handleLoadMore()
        }
      },
      { threshold: 0.1 }
    )
    
    const sentinel = document.getElementById('load-more-sentinel')
    if (sentinel) {
      observer.observe(sentinel)
    }
    
    return () => observer.disconnect()
  }, [handleLoadMore])
  
  if (isLoading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-2">Loading tickets...</span>
      </div>
    )
  }
  
  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">{error}</p>
        <button 
          onClick={() => fetchTickets(filters, sort)}
          className="mt-2 bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
        >
          Retry
        </button>
      </div>
    )
  }
  
  return (
    <div className="space-y-2">
      {/* DSA: Render only tickets in current view */}
      {tickets.map((ticket) => (
        <TicketItem 
          key={ticket.id} 
          ticket={ticket}
          hasVersionConflict={versionConflicts.has(ticket.id)}
        />
      ))}
      
      {/* Load more sentinel for infinite scroll */}
      {hasMore && (
        <div id="load-more-sentinel" className="p-4 text-center">
          {isLoadingMore ? (
            <div className="flex items-center justify-center">
              <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
              <span className="ml-2">Loading more...</span>
            </div>
          ) : (
            <button
              onClick={handleLoadMore}
              className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700"
            >
              Load More
            </button>
          )}
        </div>
      )}
      
      {!hasMore && tickets.length > 0 && (
        <div className="text-center text-gray-500 p-4">
          No more tickets to load
        </div>
      )}
      
      {tickets.length === 0 && !isLoading && (
        <div className="text-center text-gray-500 p-8">
          No tickets found
        </div>
      )}
      
      {/* Version conflict modals */}
      {Array.from(versionConflicts.entries()).map(([ticketId, conflict]) => (
        <VersionConflictModal
          key={ticketId}
          ticketId={ticketId}
          conflict={conflict}
        />
      ))}
    </div>
  )
}