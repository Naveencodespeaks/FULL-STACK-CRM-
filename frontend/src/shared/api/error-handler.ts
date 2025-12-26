export const handleApiError = (error: any) => {
  if (error.response) {
    return error.response.data.message || 'An error occurred'
  }
  return 'Network error'
}