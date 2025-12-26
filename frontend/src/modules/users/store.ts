import { create } from 'zustand'

interface UsersState {
  users: any[]
  setUsers: (users: any[]) => void
}

export const useUsersStore = create<UsersState>((set) => ({
  users: [],
  setUsers: (users) => set({ users }),
}))