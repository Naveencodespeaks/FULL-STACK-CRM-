export const vendorsApi = {
  getVendors: async () => {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/vendors`)
    return response.json()
  }
}