import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { api } from '../services/api'
import { StarRating } from '../components/StarRating'
import { ReactionButtons } from '../components/ReactionButtons'
import { MovieCard } from '../components/MovieCard'
import { ErrorMessage } from '../components/ErrorMessage'

const FALLBACK_POSTER = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjQ1MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMzAwIiBoZWlnaHQ9IjQ1MCIgZmlsbD0iIzE2MTYxZiIvPjx0ZXh0IHg9IjE1MCIgeT0iMjI1IiBmb250LWZhbWlseT0ic2Fucy1zZXJpZiIgZm9udC1zaXplPSI0OCIgZmlsbD0iIzFlMWUyZCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9Im1pZGRsZSI+8J+OrDwvdGV4dD48L3N2Zz4='

function GenrePill({ genre }) {
  return (
    <span className="inline-block px-3 py-1 bg-cinema-border text-cinema-muted text-sm rounded-full font-body">
      {genre.trim()}
    </span>
  )
}

function SkeletonDetail() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex flex-col md:flex-row gap-8">
        <div className="w-full md:w-72 flex-shrink-0">
          <div className="aspect-[2/3] skeleton rounded-2xl" />
        </div>
        <div className="flex-1 space-y-4">
          <div className="h-10 skeleton rounded w-3/4" />
          <div className="h-5 skeleton rounded w-1/4" />
          <div className="h-4 skeleton rounded w-full" />
          <div className="h-4 skeleton rounded w-5/6" />
          <div className="h-4 skeleton rounded w-4/5" />
        </div>
      </div>
    </div>
  )
}

export function MovieDetailPage({ userId, feedback, onReact }) {
  const { id } = useParams()
  const navigate = useNavigate()
  const movieId = parseInt(id, 10)

  const [movie, setMovie] = useState(null)
  const [similar, setSimilar] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [feedbackMsg, setFeedbackMsg] = useState('')

  const currentReaction = feedback[movieId] || null

  useEffect(() => {
    setLoading(true)
    setError(null)
    setFeedbackMsg('')

    Promise.all([
      api.getMovie(movieId),
      api.getSimilarMovies(movieId, 6),
    ])
      .then(([movieData, similarData]) => {
        setMovie(movieData)
        setSimilar(similarData)
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))

    window.scrollTo({ top: 0, behavior: 'smooth' })
  }, [movieId])

  const handleReact = async (reaction) => {
    if (!userId) return
    setSubmitting(true)
    try {
      await onReact(movieId, reaction)
      const messages = {
        like: '👍 Added to liked movies!',
        neutral: '😐 Marked as neutral.',
        dislike: '👎 Got it — noted.',
      }
      setFeedbackMsg(messages[reaction])
      setTimeout(() => setFeedbackMsg(''), 3000)
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) return <SkeletonDetail />
  if (error) return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <ErrorMessage message={error} onRetry={() => window.location.reload()} />
    </div>
  )
  if (!movie) return null

  const genres = movie.genre ? movie.genre.split(/[|,/]/) : []

  return (
    <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-fade-in">
      {/* Movie Detail */}
      <div className="flex flex-col md:flex-row gap-8 mb-12">
        {/* Poster */}
        <div className="w-full md:w-72 flex-shrink-0">
          <div className="rounded-2xl overflow-hidden shadow-2xl ring-1 ring-cinema-border">
            <img
              src={movie.poster_path || FALLBACK_POSTER}
              alt={movie.title}
              className="w-full aspect-[2/3] object-cover"
              onError={(e) => { e.target.src = FALLBACK_POSTER }}
            />
          </div>
        </div>

        {/* Info */}
        <div className="flex-1">
          {/* Title */}
          <h1 className="font-display font-black text-3xl sm:text-4xl text-white leading-tight mb-3">
            {movie.title}
          </h1>

          {/* Meta row */}
          <div className="flex flex-wrap items-center gap-4 mb-4">
            {movie.release_year && (
              <span className="font-mono text-cinema-gold text-sm bg-cinema-card border border-cinema-border px-3 py-1 rounded-full">
                {movie.release_year}
              </span>
            )}
            {movie.rating && <StarRating rating={movie.rating} size="lg" />}
          </div>

          {/* Genres */}
          {genres.length > 0 && (
            <div className="flex flex-wrap gap-2 mb-5">
              {genres.map((g) => <GenrePill key={g} genre={g} />)}
            </div>
          )}

          {/* Overview */}
          {movie.overview && (
            <p className="text-gray-300 leading-relaxed text-sm mb-8 max-w-xl">
              {movie.overview}
            </p>
          )}

          {/* Divider */}
          <div className="w-16 h-px bg-cinema-gold/40 mb-6" />

          {/* Reaction */}
          <div>
            <p className="text-cinema-muted text-sm mb-3 font-body">
              {currentReaction
                ? 'Update your rating:'
                : 'How do you feel about this film?'}
            </p>
            <ReactionButtons
              currentReaction={currentReaction}
              onReact={handleReact}
              submitting={submitting}
            />
            {feedbackMsg && (
              <p className="mt-3 text-sm text-cinema-gold animate-fade-in">
                {feedbackMsg}
              </p>
            )}
            {!userId && (
              <p className="text-cinema-muted text-xs mt-2">
                Loading user session...
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Similar Movies */}
      {similar.length > 0 && (
        <section>
          <div className="flex items-center gap-3 mb-5">
            <div className="w-1 h-6 bg-cinema-gold rounded-full" />
            <h2 className="font-display font-bold text-xl text-white">
              Similar Films
            </h2>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {similar.map((m) => (
              <MovieCard key={m.id} movie={m} reaction={feedback[m.id]} />
            ))}
          </div>
        </section>
      )}
    </main>
  )
}
