"use client"

import { useRouter } from 'next/navigation'
import { useAuthStore } from '@/modules/auth/store'
import { authApi } from '@/modules/auth/api'

export default function TopNav() {
  const router = useRouter()
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  const logoutStore = useAuthStore((s) => s.logout)

  const handleLogout = async () => {
    try {
      await authApi.logout()
    } catch (err) {
      // ignore errors on logout
    }
    if (typeof window !== 'undefined') localStorage.removeItem('token')
    logoutStore()
    router.push('/login')
  }

  return (
    <header className="w-full bg-white border-b">
      <div className="max-w-6xl mx-auto p-4 flex justify-between items-center">
        <div className="text-lg font-semibold">Mahavir Ops Portal</div>
        <div>
          {isAuthenticated ? (
            <button
              onClick={handleLogout}
              className="px-3 py-1 rounded bg-red-600 text-white text-sm"
            >
              Logout
            </button>
          ) : (
            <button
              onClick={() => router.push('/login')}
              className="px-3 py-1 rounded bg-blue-600 text-white text-sm"
            >
              Login
            </button>
          )}
        </div>
      </div>
    </header>
  )
}
