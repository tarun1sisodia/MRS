export function ReactionButtons({ currentReaction, onReact, submitting }) {
  const buttons = [
    { reaction: 'like', label: 'Like', emoji: '👍', activeColor: 'border-green-500 bg-green-500/20 text-green-400' },
    { reaction: 'neutral', label: 'Neutral', emoji: '😐', activeColor: 'border-cinema-muted bg-cinema-subtle/20 text-cinema-muted' },
    { reaction: 'dislike', label: 'Dislike', emoji: '👎', activeColor: 'border-red-500 bg-red-500/20 text-red-400' },
  ]

  return (
    <div className="flex gap-3">
      {buttons.map(({ reaction, label, emoji, activeColor }) => {
        const isActive = currentReaction === reaction
        return (
          <button
            key={reaction}
            onClick={() => onReact(reaction)}
            disabled={submitting}
            className={`
              flex items-center gap-2 px-5 py-3 rounded-xl font-body text-sm font-medium
              border transition-all duration-200
              ${isActive
                ? activeColor
                : 'border-cinema-border bg-cinema-card text-cinema-muted hover:border-cinema-gold/40 hover:text-gray-200'
              }
              ${submitting ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer active:scale-95'}
              ${isActive ? 'animate-pulse-gold' : ''}
            `}
          >
            <span className="text-lg">{emoji}</span>
            <span className="hidden sm:inline">{label}</span>
          </button>
        )
      })}
    </div>
  )
}
