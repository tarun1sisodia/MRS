import { useState, useEffect } from 'react'
import { api } from '../services/api'

const USER_ID_KEY = 'cinematch_user_id'

export function useUser() {
  const [userId, setUserId] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const initUser = async () => {
      try {
        const stored = localStorage.getItem(USER_ID_KEY)
        if (stored) {
          // Verify user still exists
          try {
            await api.getUser(stored)
            setUserId(stored)
          } catch {
            // User not found, create new one
            const newUser = await api.createUser()
            localStorage.setItem(USER_ID_KEY, newUser.id)
            setUserId(newUser.id)
          }
        } else {
          const newUser = await api.createUser()
          localStorage.setItem(USER_ID_KEY, newUser.id)
          setUserId(newUser.id)
        }
      } catch (err) {
        console.error('Failed to initialize user:', err)
        // Fallback: generate a local UUID-like ID
        const fallbackId = `local-${Date.now()}-${Math.random().toString(36).slice(2)}`
        localStorage.setItem(USER_ID_KEY, fallbackId)
        setUserId(fallbackId)
      } finally {
        setLoading(false)
      }
    }

    initUser()
  }, [])

  return { userId, loading }
}
