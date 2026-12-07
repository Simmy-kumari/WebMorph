import { useEffect, useState } from 'react'
import { authLogout, getHealth, getProfile } from './api'
import { AuthScreen } from './screens/AuthScreen'
import { LandingPage } from './screens/LandingPage'

export function App() {
  const [user, setUser] = useState(null)
  const [checking, setChecking] = useState(true)
  const [googleConfigured, setGoogleConfigured] = useState(false)

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const oauthToken = params.get('token')
    if (oauthToken) {
      localStorage.setItem('webmorph_token', oauthToken)
      window.history.replaceState({}, document.title, window.location.pathname)
    }

    getHealth()
      .then((h) => setGoogleConfigured(Boolean(h.google_oauth_configured)))
      .catch(() => {})

    const token = localStorage.getItem('webmorph_token')
    if (!token) {
      setChecking(false)
      return
    }

    getProfile()
      .then((res) => setUser(res.user))
      .catch(() => {
        localStorage.removeItem('webmorph_token')
        setUser(null)
      })
      .finally(() => setChecking(false))
  }, [])

  if (checking) {
    return (
      <div className="app-outer-frame">
        <div className="app-cream-window" style={{ alignItems: 'center', justifyContent: 'center' }}>
          <p>Verifying session...</p>
        </div>
      </div>
    )
  }

  if (!user) {
    return (
      <AuthScreen
        googleConfigured={googleConfigured}
        onAuthenticated={(token, authUser) => {
          localStorage.setItem('webmorph_token', token)
          setUser(authUser)
        }}
      />
    )
  }

  return (
    <LandingPage
      user={user}
      onLogout={async () => {
        await authLogout().catch(() => {})
        localStorage.removeItem('webmorph_token')
        setUser(null)
      }}
    />
  )
}

export default App
