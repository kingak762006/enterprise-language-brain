import { useEffect } from 'react'
import { useStore } from './store'
import LoginPage from './pages/LoginPage'
import ChatPage from './pages/ChatPage'
import AdminPage from './pages/AdminPage'
import AnalyticsPage from './pages/AnalyticsPage'
import Layout from './components/layout/Layout'

function AppViews() {
  const { activeView } = useStore()
  return (
    <Layout>
      {activeView === 'chat'      && <ChatPage/>}
      {activeView === 'admin'     && <AdminPage/>}
      {activeView === 'analytics' && <AnalyticsPage/>}
    </Layout>
  )
}

export default function App() {
  const { user, token } = useStore()

  useEffect(() => {
    // Sync token to localStorage on mount
    if (token) localStorage.setItem('elb_token', token)
  }, [token])

  if (!user || !token) return <LoginPage/>
  return <AppViews/>
}
