export const API_ENDPOINTS = {
  AUTH: '/auth',
  USERS: '/users',
  TICKETS: '/tickets',
  ASSETS: '/assets',
  VENDORS: '/vendors',
  CALENDAR: '/calendar',
  AUDIT: '/audit'
}

export const TICKET_STATUS = {
  OPEN: 'open',
  IN_PROGRESS: 'in_progress',
  RESOLVED: 'resolved',
  CLOSED: 'closed'
} as const