export interface AuditLog {
  id: number
  user_id: number
  action: string
  resource: string
  details: string
  timestamp: string
}