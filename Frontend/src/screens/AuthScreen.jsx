import { useEffect, useState } from 'react'
import { KeyRound, Mail, ShieldCheck, Sparkles, User } from 'lucide-react'
import { API_URL, authLogin, authRegister, authSendOtp, authVerifyOtp } from '../api'

export function AuthScreen({ onAuthenticated, googleConfigured }) {
  const [tab, setTab] = useState('login') // 'login' | 'register' | 'otp'
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [otpCode, setOtpCode] = useState('')
  const [demoOtp, setDemoOtp] = useState('')
  const [cooldown, setCooldown] = useState(0)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (cooldown <= 0) return undefined
    const timer = setTimeout(() => setCooldown((c) => c - 1), 1000)
    return () => clearTimeout(timer)
  }, [cooldown])

  const handleLogin = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await authLogin({ email, password })
      onAuthenticated(res.access_token, res.user)
    } catch (err) {
      const msg = err?.response?.data?.detail || 'Login failed.'
      setError(msg)
      if (err?.response?.status === 403) {
        setTab('otp')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleRegister = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await authRegister({ name, email, password })
      setDemoOtp(
        res.email_sent
          ? `OTP sent to ${email}. Check your inbox.`
          : `Local Demo OTP: ${res.demo_otp_preview}`
      )
      setCooldown(30)
      setTab('otp')
    } catch (err) {
      setError(err?.response?.data?.detail || 'Registration failed.')
    } finally {
      setLoading(false)
    }
  }

  const handleSendOtp = async () => {
    if (!email.trim() || cooldown > 0) return
    setError('')
    try {
      const res = await authSendOtp(email.trim())
      setDemoOtp(
        res.email_sent
          ? `OTP sent to ${email.trim()}. Check your inbox.`
          : `Local Demo OTP: ${res.demo_otp_preview}`
      )
      setCooldown(30)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not send OTP.')
    }
  }

  const handleVerifyOtp = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await authVerifyOtp(email, otpCode)
      onAuthenticated(res.access_token, res.user)
    } catch (err) {
      setError(err?.response?.data?.detail || 'OTP verification failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-outer-frame">
      <div
        className="app-cream-window"
        style={{ maxWidth: 500, minHeight: 'auto', alignSelf: 'center', flexDirection: 'column', padding: 32 }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 16 }}>
          <span className="brand-mark">
            <Sparkles size={18} />
          </span>
          <div>
            <h1 style={{ fontSize: '1.35rem' }}>WebMorph</h1>
            <p style={{ margin: 0, fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
              Sign in to access your adaptive workspace
            </p>
          </div>
        </div>

        {/* Google OAuth Button (never asks for Gmail password) */}
        <button
          type="button"
          className="btn"
          style={{ width: '100%', marginBottom: 16 }}
          onClick={() => {
            if (!googleConfigured) {
              setError('Google OAuth requires GOOGLE_CLIENT_ID in Backend/.env. Use Email OTP or Register below.')
              return
            }
            window.location.href = `${API_URL}/auth/google`
          }}
        >
          Continue with Google OAuth
        </button>

        <div style={{ display: 'flex', gap: 8, marginBottom: 14 }}>
          {[
            { id: 'login', label: 'Login' },
            { id: 'register', label: 'Register' },
            { id: 'otp', label: 'Email OTP' },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              className={`btn ${tab === t.id ? 'btn-primary' : ''}`}
              style={{ flex: 1 }}
              onClick={() => {
                setError('')
                setTab(t.id)
              }}
            >
              {t.label}
            </button>
          ))}
        </div>

        {error && (
          <div className="card" style={{ borderLeft: '4px solid #DC2626', marginBottom: 12, padding: 10, fontSize: '0.83rem' }}>
            {error}
          </div>
        )}

        {demoOtp && (
          <div className="card" style={{ borderLeft: '4px solid #059669', marginBottom: 12, padding: 10, fontSize: '0.83rem' }}>
            {demoOtp}
          </div>
        )}

        {tab === 'login' && (
          <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ position: 'relative' }}>
              <Mail size={15} style={{ position: 'absolute', left: 10, top: 14, color: 'var(--text-secondary)' }} />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Email address"
                aria-label="Email address"
                style={{ width: '100%', minHeight: 44, padding: '8px 12px 8px 34px', borderRadius: 10, border: '1px solid var(--border-color)' }}
              />
            </div>
            <div style={{ position: 'relative' }}>
              <KeyRound size={15} style={{ position: 'absolute', left: 10, top: 14, color: 'var(--text-secondary)' }} />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Password"
                aria-label="Password"
                style={{ width: '100%', minHeight: 44, padding: '8px 12px 8px 34px', borderRadius: 10, border: '1px solid var(--border-color)' }}
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>
        )}

        {tab === 'register' && (
          <form onSubmit={handleRegister} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ position: 'relative' }}>
              <User size={15} style={{ position: 'absolute', left: 10, top: 14, color: 'var(--text-secondary)' }} />
              <input
                type="text"
                required
                minLength={2}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Full name"
                aria-label="Full name"
                style={{ width: '100%', minHeight: 44, padding: '8px 12px 8px 34px', borderRadius: 10, border: '1px solid var(--border-color)' }}
              />
            </div>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Email address"
              aria-label="Email address"
              style={{ minHeight: 44, padding: '8px 12px', borderRadius: 10, border: '1px solid var(--border-color)' }}
            />
            <input
              type="password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Password (min 6 characters)"
              aria-label="Password"
              style={{ minHeight: 44, padding: '8px 12px', borderRadius: 10, border: '1px solid var(--border-color)' }}
            />
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Registering...' : 'Register & Send Email OTP'}
            </button>
          </form>
        )}

        {tab === 'otp' && (
          <form onSubmit={handleVerifyOtp} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ display: 'flex', gap: 8 }}>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Email address"
                aria-label="Email for OTP"
                style={{ flex: 1, minHeight: 44, padding: '8px 12px', borderRadius: 10, border: '1px solid var(--border-color)' }}
              />
              <button type="button" className="btn" onClick={handleSendOtp} disabled={cooldown > 0}>
                {cooldown > 0 ? `Resend (${cooldown}s)` : 'Send OTP'}
              </button>
            </div>
            <input
              type="text"
              required
              maxLength={6}
              value={otpCode}
              onChange={(e) => setOtpCode(e.target.value)}
              placeholder="Enter 6-digit OTP"
              aria-label="6-digit OTP"
              style={{ minHeight: 44, padding: '8px 12px', borderRadius: 10, border: '1px solid var(--border-color)' }}
            />
            <button type="submit" className="btn btn-primary" disabled={loading}>
              <ShieldCheck size={16} />
              {loading ? 'Verifying...' : 'Verify OTP & Enter WebMorph'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
