export function ErrorMessage({ message, onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <div className="text-5xl mb-4">⚠️</div>
      <h2 className="font-display text-xl text-gray-200 mb-2">Something went wrong</h2>
      <p className="text-cinema-muted text-sm mb-6 max-w-sm">{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-6 py-2.5 rounded-xl bg-cinema-gold text-cinema-black font-medium text-sm hover:bg-cinema-gold-light transition-colors"
        >
          Try Again
        </button>
      )}
    </div>
  )
}
