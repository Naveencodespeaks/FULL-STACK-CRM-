import { create } from 'zustand'
import { Ticket, TicketState, TicketFilters, TicketSort, VersionConflictError } from './types'
import { ticketsApi, TicketListResponse } from './api'

// DSA: Map-based store for O(1) lookups + ordered rendering
export const useTicketsStore = create<TicketState & {
  // Actions
  fetchTickets: (filters: TicketFilters, sort: TicketSort) => Promise<void>
  loadMoreTickets: () => Promise<void>
  updateTicket: (id: number, data: Partial<Ticket>) => Promise<void>
  addTicket: (ticket: Ticket) => void
  clearTickets: () => void
  clearVersionConflict: (ticketId: number) => void
}>((set, get) => ({
  // Initial state
  ticketsById: new Map(),
  orderedIds: [],
  nextCursor: undefined,
  hasMore: true,
  isLoading: false,
  isLoadingMore: false,
  currentFilters: {},
  currentSort: { field: 'created_at', direction: 'desc' },
  error: undefined,
  versionConflicts: new Map(),
  
  // DSA: Initial fetch - replaces entire dataset
  fetchTickets: async (filters: TicketFilters, sort: TicketSort) => {
    set({ isLoading: true, error: undefined })
    
    try {
      const response: TicketListResponse = await ticketsApi.fetchTickets(filters, sort)
      
      // DSA: Build Map for O(1) lookups
      const ticketsById = new Map<number, Ticket>()
      const orderedIds: number[] = []
      
      response.items.forEach(ticket => {
        ticketsById.set(ticket.id, ticket)
        orderedIds.push(ticket.id)
      })
      
      set({
        ticketsById,
        orderedIds,
        nextCursor: response.meta.next_cursor,
        hasMore: response.meta.has_next,
        currentFilters: filters,
        currentSort: sort,
        isLoading: false
      })
    } catch (error: any) {
      set({ 
        error: error.response?.data?.detail || 'Failed to fetch tickets',
        isLoading: false 
      })
    }
  },
  
  // DSA: Append-only loading (no refetch of existing data)
  loadMoreTickets: async () => {
    const state = get()
    if (!state.hasMore || state.isLoadingMore || !state.nextCursor) return
    
    set({ isLoadingMore: true })
    
    try {
      const response: TicketListResponse = await ticketsApi.fetchMoreTickets(
        state.nextCursor,
        state.currentFilters,
        state.currentSort
      )
      
      // DSA: Append to existing Map and ordered list
      const newTicketsById = new Map(state.ticketsById)
      const newOrderedIds = [...state.orderedIds]
      
      response.items.forEach(ticket => {
        if (!newTicketsById.has(ticket.id)) {
          newTicketsById.set(ticket.id, ticket)
          newOrderedIds.push(ticket.id)
        }
      })
      
      set({
        ticketsById: newTicketsById,
        orderedIds: newOrderedIds,
        nextCursor: response.meta.next_cursor,
        hasMore: response.meta.has_next,
        isLoadingMore: false
      })
    } catch (error: any) {
      set({ 
        error: error.response?.data?.detail || 'Failed to load more tickets',
        isLoadingMore: false 
      })
    }
  },
  
  // DSA: Optimistic update with version conflict handling
  updateTicket: async (id: number, data: Partial<Ticket>) => {
    const state = get()
    const currentTicket = state.ticketsById.get(id)
    if (!currentTicket) return
    
    try {
      const updatedTicket = await ticketsApi.updateTicket(
        id, 
        data, 
        currentTicket.version
      )
      
      // DSA: Update in Map (O(1) operation)
      const newTicketsById = new Map(state.ticketsById)
      newTicketsById.set(id, updatedTicket)
      
      // Clear any existing version conflict
      const newVersionConflicts = new Map(state.versionConflicts)
      newVersionConflicts.delete(id)
      
      set({ 
        ticketsById: newTicketsById,
        versionConflicts: newVersionConflicts
      })
    } catch (error: any) {
      if (error.response?.status === 409) {
        // Handle version conflict
        const conflictData = error.response.data.detail
        const newVersionConflicts = new Map(state.versionConflicts)
        newVersionConflicts.set(id, conflictData)
        
        set({ versionConflicts: newVersionConflicts })
      } else {
        set({ error: error.response?.data?.detail || 'Failed to update ticket' })
      }
    }
  },
  
  // DSA: Add new ticket (prepend to maintain sort order)
  addTicket: (ticket: Ticket) => {
    const state = get()
    const newTicketsById = new Map(state.ticketsById)
    newTicketsById.set(ticket.id, ticket)
    
    // Prepend to ordered list (assuming newest first)
    const newOrderedIds = [ticket.id, ...state.orderedIds]
    
    set({
      ticketsById: newTicketsById,
      orderedIds: newOrderedIds
    })
  },
  
  // Clear all tickets (for filter changes)
  clearTickets: () => {
    set({
      ticketsById: new Map(),
      orderedIds: [],
      nextCursor: undefined,
      hasMore: true,
      error: undefined
    })
  },
  
  // Clear version conflict
  clearVersionConflict: (ticketId: number) => {
    const state = get()
    const newVersionConflicts = new Map(state.versionConflicts)
    newVersionConflicts.delete(ticketId)
    set({ versionConflicts: newVersionConflicts })
  }
}))