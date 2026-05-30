import { useState, useEffect, useCallback } from 'react'
import { api } from '../services/api'

const FEEDBACK_KEY = 'cinematch_feedback'

export function useFeedback(userId) {
  const [feedback, setFeedback] = useState({}) // { movieId: 'like'|'neutral'|'dislike' }
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    const stored = localStorage.getItem(FEEDBACK_KEY)
    if (stored) {
      try {
        setFeedback(JSON.parse(stored))
      } catch {
        // ignore parse error
      }
    }
  }, [])

  useEffect(() => {
    if (!userId) return
    // Sync from backend on mount
    api.getUserFeedback(userId).then((feedbacks) => {
      const map = {}
      feedbacks.forEach((f) => {
        map[f.movie_id] = f.reaction
      })
      setFeedback(map)
      localStorage.setItem(FEEDBACK_KEY, JSON.stringify(map))
    }).catch(() => {
      // Keep local state if backend fails
    })
  }, [userId])

  const submitFeedback = useCallback(
    async (movieId, reaction) => {
      if (!userId) return

      // Optimistic local update
      const previous = feedback[movieId]
      const updated = { ...feedback, [movieId]: reaction }
      setFeedback(updated)
      localStorage.setItem(FEEDBACK_KEY, JSON.stringify(updated))

      setSubmitting(true)
      try {
        await api.postFeedback(userId, movieId, reaction)
      } catch (err) {
        console.error('Failed to submit feedback:', err)
        // Rollback on error
        const rolled = { ...updated }
        if (previous) {
          rolled[movieId] = previous
        } else {
          delete rolled[movieId]
        }
        setFeedback(rolled)
        localStorage.setItem(FEEDBACK_KEY, JSON.stringify(rolled))
      } finally {
        setSubmitting(false)
      }
    },
    [userId, feedback]
  )

  const getReaction = useCallback(
    (movieId) => feedback[movieId] || null,
    [feedback]
  )

  const likedCount = Object.values(feedback).filter((r) => r === 'like').length
  const totalCount = Object.keys(feedback).length

  return { feedback, submitFeedback, getReaction, submitting, likedCount, totalCount }
}
