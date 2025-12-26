"use client"

import { useEffect } from 'react'
import { authApi } from '@/modules/auth/api'
import { useAuthStore } from '@/modules/auth/store'

export default function AuthLoader() {
  const setUser = useAuthStore((s) => s.setUser)
  const setToken = useAuthStore((s) => s.setToken)
  const logout = useAuthStore((s) => s.logout)

  useEffect(() => {
    const init = async () => {
      try {
        const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null
        if (!token) return
        setToken(token)
        const user = await authApi.getCurrentUser()
        if (user) setUser(user)
      } catch (err) {
        // token might be invalid; clear local state
        if (typeof window !== 'undefined') localStorage.removeItem('token')
        logout()
      }
    }

    init()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return null
}
