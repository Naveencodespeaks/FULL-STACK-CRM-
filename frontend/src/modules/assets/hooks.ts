import { useQuery } from '@tanstack/react-query'
import { assetsApi } from './api'

export const useAssets = () => {
  return useQuery({
    queryKey: ['assets'],
    queryFn: assetsApi.getAssets,
  })
}