import { useQuery } from '@tanstack/react-query'
import { ticketsApi } from './api'

export const useTickets = () => {
  return useQuery({
    queryKey: ['tickets'],
    queryFn: ticketsApi.getTickets,
  })
}