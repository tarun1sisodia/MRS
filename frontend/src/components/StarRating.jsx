export function StarRating({ rating, size = 'sm' }) {
  if (!rating) return null

  const filled = Math.round(rating / 2)
  const sizeClass = size === 'lg' ? 'text-lg' : 'text-sm'

  return (
    <div className={`flex items-center gap-1 ${sizeClass}`}>
      {[1, 2, 3, 4, 5].map((star) => (
        <span
          key={star}
          className={star <= filled ? 'text-cinema-gold' : 'text-cinema-subtle'}
        >
          ★
        </span>
      ))}
      <span className="text-cinema-muted text-xs ml-1 font-mono">{rating.toFixed(1)}</span>
    </div>
  )
}
