export const auditApi = {
  getAuditLogs: async () => {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/audit`)
    return response.json()
  }
}