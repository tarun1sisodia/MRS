import { useState, useEffect } from 'react'
import { api } from '../services/api'
import { MovieCard } from './MovieCard'
import { SkeletonCard } from './SkeletonCard'

export function RecommendationSection({ userId, feedback, triggerRefresh }) {
  const [recommendations, setRecommendations] = useState([])
  const [basedOn, setBasedOn] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!userId) return
    const totalFeedback = Object.keys(feedback).length
    if (totalFeedback === 0) return

    setLoading(true)
    setError(null)

    api.getRecommendations(userId, 10)
      .then((data) => {
        setRecommendations(data.movies)
        setBasedOn(data.based_on)
      })
      .catch((err) => {
        setError(err.message)
      })
      .finally(() => setLoading(false))
  }, [userId, triggerRefresh, feedback])

  const totalFeedback = Object.keys(feedback).length
  if (totalFeedback === 0) return null

  return (
    <section className="mt-12 mb-8">
      <div className="flex items-start justify-between mb-6">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <div className="w-1 h-7 bg-cinema-gold rounded-full" />
            <h2 className="font-display font-bold text-2xl text-white">
              Recommended For You
            </h2>
          </div>
          {basedOn.length > 0 && (
            <p className="text-cinema-muted text-sm ml-4 pl-3">
              Based on:{' '}
              {basedOn.map((t, i) => (
                <span key={t}>
                  <span className="text-cinema-gold italic">{t}</span>
                  {i < basedOn.length - 1 ? ', ' : ''}
                </span>
              ))}
            </p>
          )}
        </div>

        <div className="text-cinema-muted text-sm font-mono bg-cinema-card border border-cinema-border px-3 py-1.5 rounded-lg">
          {recommendations.length} picks
        </div>
      </div>

      {error && (
        <div className="text-red-400 text-sm bg-red-900/20 border border-red-900/40 rounded-xl p-4">
          Failed to load recommendations: {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {Array.from({ length: 10 }).map((_, i) => <SkeletonCard key={i} />)}
        </div>
      ) : recommendations.length > 0 ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {recommendations.map((movie) => (
            <MovieCard
              key={movie.id}
              movie={movie}
              reaction={feedback[movie.id]}
            />
          ))}
        </div>
      ) : (
        !loading && (
          <div className="text-center py-12 text-cinema-muted">
            <div className="text-4xl mb-3">🎬</div>
            <p>Rate more movies to get personalized recommendations.</p>
          </div>
        )
      )}
    </section>
  )
}
