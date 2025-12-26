import type { Metadata } from 'next'
import '@/shared/styles/globals.css'
import AuthLoader from '@/shared/components/AuthLoader'
import TopNav from '@/shared/components/TopNav'

export const metadata: Metadata = {
  title: 'Mahavir Ops Portal',
  description: 'Operations Portal for Mahavir',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>
        <AuthLoader />
        <TopNav />
        {children}
      </body>
    </html>
  )
}