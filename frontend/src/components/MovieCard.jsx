import { useNavigate } from 'react-router-dom'
import { StarRating } from './StarRating'

const FALLBACK_POSTER = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjQ1MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMzAwIiBoZWlnaHQ9IjQ1MCIgZmlsbD0iIzE2MTYxZiIvPjx0ZXh0IHg9IjE1MCIgeT0iMjI1IiBmb250LWZhbWlseT0ic2Fucy1zZXJpZiIgZm9udC1zaXplPSI0OCIgZmlsbD0iIzFlMWUyZCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9Im1pZGRsZSI+🎬PC90ZXh0Pjwvc3ZnPg=='

function GenrePill({ genre }) {
  return (
    <span className="inline-block px-2 py-0.5 bg-cinema-border text-cinema-muted text-xs rounded font-body tracking-wide">
      {genre.trim()}
    </span>
  )
}

export function MovieCard({ movie, reaction }) {
  const navigate = useNavigate()

  const genres = movie.genre
    ? movie.genre.split(/[|,/]/).slice(0, 2)
    : []

  const reactionBorderColor =
    reaction === 'like'
      ? 'border-green-500/60'
      : reaction === 'dislike'
      ? 'border-red-500/40'
      : reaction === 'neutral'
      ? 'border-cinema-muted/40'
      : 'border-cinema-border'

  return (
    <article
      onClick={() => navigate(`/movie/${movie.id}`)}
      className={`
        group relative cursor-pointer rounded-xl overflow-hidden
        bg-cinema-card border ${reactionBorderColor}
        card-hover animate-fade-up
      `}
    >
      {/* Poster */}
      <div className="relative aspect-[2/3] overflow-hidden bg-cinema-dark">
        <img
          src={movie.poster_path || FALLBACK_POSTER}
          alt={movie.title}
          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
          onError={(e) => { e.target.src = FALLBACK_POSTER }}
          loading="lazy"
        />

        {/* Overlay gradient */}
        <div className="absolute inset-0 bg-gradient-to-t from-cinema-card via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />

        {/* Year badge */}
        {movie.release_year && (
          <div className="absolute top-2 right-2 bg-cinema-black/80 backdrop-blur-sm text-cinema-gold text-xs font-mono px-2 py-1 rounded">
            {movie.release_year}
          </div>
        )}

        {/* Reaction indicator */}
        {reaction && (
          <div className="absolute top-2 left-2 text-lg">
            {reaction === 'like' ? '👍' : reaction === 'dislike' ? '👎' : '😐'}
          </div>
        )}
      </div>

      {/* Info */}
      <div className="p-3">
        <h3 className="font-display font-bold text-sm leading-tight text-gray-100 mb-2 line-clamp-2 group-hover:text-cinema-gold transition-colors duration-200">
          {movie.title}
        </h3>

        <div className="flex flex-wrap gap-1 mb-2">
          {genres.map((g) => (
            <GenrePill key={g} genre={g} />
          ))}
        </div>

        {movie.rating && <StarRating rating={movie.rating} />}
      </div>
    </article>
  )
}
