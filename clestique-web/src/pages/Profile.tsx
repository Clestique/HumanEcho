import { useEffect, useState } from 'react'

type ProfileData = {
  fullName: string
  email: string
  bio: string
}

const STORAGE_KEY = 'clestique.profile.v1'

export default function Profile() {
  const [form, setForm] = useState<ProfileData>({ fullName: '', email: '', bio: '' })
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) {
      try {
        const parsed = JSON.parse(raw) as ProfileData
        setForm(parsed)
      } catch {
        // ignore malformed
      }
    }
    // also hydrate user id for chat
    const rawUser = localStorage.getItem('clestique.userId')
    if (!rawUser && form.email) {
      localStorage.setItem('clestique.userId', form.email)
    }
  }, [])

  function handleChange<K extends keyof ProfileData>(key: K, value: ProfileData[K]) {
    setSaved(false)
    setForm(prev => ({ ...prev, [key]: value }))
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    localStorage.setItem(STORAGE_KEY, JSON.stringify(form))
    if (form.email) {
      localStorage.setItem('clestique.userId', form.email)
    }
    setSaved(true)
  }

  return (
    <section className="profile">
      <h2 className="page-title">Profile</h2>
      <form className="profile-form" onSubmit={handleSubmit}>
        <label>
          <span>Full name</span>
          <input
            type="text"
            value={form.fullName}
            onChange={(e) => handleChange('fullName', e.target.value)}
            placeholder="Jane Doe"
          />
        </label>
        <label>
          <span>Email</span>
          <input
            type="email"
            value={form.email}
            onChange={(e) => handleChange('email', e.target.value)}
            placeholder="jane@company.com"
          />
        </label>
        <label>
          <span>Bio</span>
          <textarea
            rows={4}
            value={form.bio}
            onChange={(e) => handleChange('bio', e.target.value)}
            placeholder="Tell us about yourself..."
          />
        </label>
        <div className="form-actions">
          <button type="submit">Save</button>
          {saved && <span className="muted">Saved!</span>}
        </div>
      </form>
    </section>
  )
}


