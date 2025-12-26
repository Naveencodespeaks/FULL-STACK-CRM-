export const PERMISSIONS = {
  USERS: {
    CREATE: 'users:create',
    READ: 'users:read',
    UPDATE: 'users:update',
    DELETE: 'users:delete'
  },
  TICKETS: {
    CREATE: 'tickets:create',
    READ: 'tickets:read',
    UPDATE: 'tickets:update',
    DELETE: 'tickets:delete'
  },
  ASSETS: {
    CREATE: 'assets:create',
    READ: 'assets:read',
    UPDATE: 'assets:update',
    DELETE: 'assets:delete'
  }
}

export const hasPermission = (userPermissions: string[], permission: string): boolean => {
  return userPermissions.includes(permission)
}