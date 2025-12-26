import apiClient from '@/shared/api/client'
import { TicketFilters, TicketSort } from './types'

export interface CursorPaginationMeta {
  size: number
  has_next: boolean
  next_cursor?: string
  prev_cursor?: string
}

export interface TicketListResponse {
  items: Ticket[]
  meta: CursorPaginationMeta
}

export interface VersionConflictError {
  message: string
  current_version: number
  expected_version: number
  last_modified: string
}

// DSA: Cursor-based API calls for O(log n + limit) performance
export const ticketsApi = {
  // Initial fetch (no cursor)
  async fetchTickets(
    filters: TicketFilters,
    sort: TicketSort,
    size: number = 20
  ): Promise<TicketListResponse> {
    const params = new URLSearchParams({
      size: size.toString(),
      sort_field: sort.field,
      sort_direction: sort.direction,
    })
    
    // Add filters
    if (filters.status?.length) {
      filters.status.forEach(s => params.append('status', s))
    }
    if (filters.priority?.length) {
      filters.priority.forEach(p => params.append('priority', p))
    }
    if (filters.assigned_to) {
      params.append('assigned_to', filters.assigned_to.toString())
    }
    
    const response = await apiClient.get(`/tickets/cursor?${params}`)
    return response.data
  },
  
  // Load more with cursor (append-only)
  async fetchMoreTickets(
    cursor: string,
    filters: TicketFilters,
    sort: TicketSort,
    size: number = 20
  ): Promise<TicketListResponse> {
    const params = new URLSearchParams({
      size: size.toString(),
      cursor,
      cursor_direction: 'next',
      sort_field: sort.field,
      sort_direction: sort.direction,
    })
    
    // Add filters
    if (filters.status?.length) {
      filters.status.forEach(s => params.append('status', s))
    }
    if (filters.priority?.length) {
      filters.priority.forEach(p => params.append('priority', p))
    }
    if (filters.assigned_to) {
      params.append('assigned_to', filters.assigned_to.toString())
    }
    
    const response = await apiClient.get(`/tickets/cursor?${params}`)
    return response.data
  },
  
  // Update with optimistic locking
  async updateTicket(
    id: number,
    data: Partial<Ticket>,
    expectedVersion: number
  ): Promise<Ticket> {
    const response = await apiClient.put(
      `/tickets/${id}?version=${expectedVersion}`,
      data
    )
    return response.data
  },
  
  async getTicket(id: number): Promise<Ticket> {
    const response = await apiClient.get(`/tickets/${id}`)
    return response.data
  },
  
  async createTicket(data: CreateTicketData): Promise<Ticket> {
    const response = await apiClient.post('/tickets', data)
    return response.data
  }
}