export interface Ticket {
  id: number
  title: string
  description?: string
  status: 'open' | 'in_progress' | 'resolved' | 'closed' | 'reopened'
  priority: 'low' | 'medium' | 'high' | 'critical'
  category_id: number
  created_by: number
  assigned_to?: number
  created_at: string
  updated_at: string
  resolved_at?: string
  closed_at?: string
  due_at?: string
  version: number // For optimistic locking
}

export interface CreateTicketData {
  title: string
  description?: string
  priority: 'low' | 'medium' | 'high' | 'critical'
  category_id: number
}

export interface TicketFilters {
  status?: string[]
  priority?: string[]
  category_id?: number[]
  assigned_to?: number
  created_by?: number
}

export interface TicketSort {
  field: 'created_at' | 'priority' | 'due_at' | 'updated_at'
  direction: 'asc' | 'desc'
}

// DSA: State structure for O(1) lookups and ordered rendering
export interface TicketState {
  // Map for O(1) ticket lookup by ID
  ticketsById: Map<number, Ticket>
  
  // Ordered list of IDs for rendering (maintains sort order from backend)
  orderedIds: number[]
  
  // Cursor pagination metadata
  nextCursor?: string
  hasMore: boolean
  
  // Loading states
  isLoading: boolean
  isLoadingMore: boolean
  
  // Current filters and sort (for consistency)
  currentFilters: TicketFilters
  currentSort: TicketSort
  
  // Error handling
  error?: string
  versionConflicts: Map<number, VersionConflictError>
}

export interface VersionConflictError {
  message: string
  current_version: number
  expected_version: number
  last_modified: string
}