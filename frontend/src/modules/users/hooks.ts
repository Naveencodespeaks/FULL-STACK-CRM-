import { useQuery, useMutation } from '@tanstack/react-query'
import { usersApi } from './api'

export const useUsers = () => {
  return useQuery({
    queryKey: ['users'],
    queryFn: usersApi.getUsers,
  })
}

export const useCreateUser = () => {
  return useMutation({
    mutationFn: usersApi.createUser,
  })
}