import { useState, useEffect, useCallback } from 'react'
import { api } from '../services/api'
import { MovieCard } from '../components/MovieCard'
import { SkeletonGrid } from '../components/SkeletonCard'
import { SearchBar } from '../components/SearchBar'
import { RecommendationSection } from '../components/RecommendationSection'
import { ErrorMessage } from '../components/ErrorMessage'

export function HomePage({ userId, feedback }) {
  const [movies, setMovies] = useState([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [search, setSearch] = useState('')
  const [recRefresh, setRecRefresh] = useState(0)

  const fetchMovies = useCallback(async (searchTerm = '') => {
    setLoading(true)
    setError(null)
    try {
      const data = await api.getMovies({ search: searchTerm, limit: 30 })
      setMovies(data.movies)
      setTotal(data.total)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchMovies()
  }, [fetchMovies])

  // Refresh recommendations when feedback changes
  useEffect(() => {
    setRecRefresh((n) => n + 1)
  }, [feedback])

  const handleSearch = (term) => {
    setSearch(term)
    fetchMovies(term)
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Hero */}
      <div className="mb-10 text-center">
        <p className="text-cinema-muted text-sm font-mono tracking-widest uppercase mb-3">
          Discover • Rate • Explore
        </p>
        <h1 className="font-display font-black text-4xl sm:text-5xl lg:text-6xl text-white mb-4">
          Find Your Next{' '}
          <span className="gold-gradient">Favourite Film</span>
        </h1>
        <p className="text-cinema-muted max-w-lg mx-auto text-sm">
          Rate movies you've seen, and our recommendation engine will surface films you'll love.
        </p>
      </div>

      {/* Search */}
      <div className="flex justify-center mb-8">
        <SearchBar onSearch={handleSearch} initialValue={search} />
      </div>

      {/* Recommendations (only when user has feedback) */}
      {userId && (
        <RecommendationSection
          userId={userId}
          feedback={feedback}
          triggerRefresh={recRefresh}
        />
      )}

      {/* Movie Grid Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-1 h-7 bg-cinema-gold rounded-full" />
          <h2 className="font-display font-bold text-2xl text-white">
            {search ? `Results for "${search}"` : 'Popular Movies'}
          </h2>
        </div>
        {!loading && (
          <span className="text-cinema-muted text-sm font-mono bg-cinema-card border border-cinema-border px-3 py-1.5 rounded-lg">
            {total} films
          </span>
        )}
      </div>

      {/* States */}
      {error && <ErrorMessage message={error} onRetry={() => fetchMovies(search)} />}

      {loading ? (
        <SkeletonGrid count={24} />
      ) : movies.length === 0 ? (
        <div className="text-center py-20">
          <div className="text-5xl mb-4">🎬</div>
          <p className="text-cinema-muted">No movies found for "{search}"</p>
          <button
            onClick={() => handleSearch('')}
            className="mt-4 text-cinema-gold hover:underline text-sm"
          >
            Clear search
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
          {movies.map((movie) => (
            <MovieCard
              key={movie.id}
              movie={movie}
              reaction={feedback[movie.id]}
            />
          ))}
        </div>
      )}
    </main>
  )
}
