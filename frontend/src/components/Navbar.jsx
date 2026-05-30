import { useNavigate, useLocation } from 'react-router-dom'

export function Navbar({ likedCount, totalCount }) {
  const navigate = useNavigate()
  const location = useLocation()
  const isHome = location.pathname === '/'

  return (
    <header className="sticky top-0 z-50 bg-cinema-black/90 backdrop-blur-md border-b border-cinema-border">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-3 group"
          >
            <div className="w-8 h-8 rounded-lg bg-cinema-gold flex items-center justify-center text-cinema-black font-mono font-bold text-sm group-hover:scale-110 transition-transform">
              C
            </div>
            <span className="font-display font-bold text-lg text-white hidden sm:block">
              Cine<span className="text-cinema-gold">Match</span>
            </span>
          </button>

          {/* Stats */}
          <div className="flex items-center gap-4">
            {totalCount > 0 && (
              <div className="flex items-center gap-2 text-sm text-cinema-muted">
                <span className="text-cinema-gold font-mono font-medium">{likedCount}</span>
                <span>liked</span>
                <span className="text-cinema-border">·</span>
                <span className="text-cinema-gold font-mono font-medium">{totalCount}</span>
                <span>rated</span>
              </div>
            )}

            {!isHome && (
              <button
                onClick={() => navigate('/')}
                className="flex items-center gap-2 text-sm text-cinema-muted hover:text-cinema-gold transition-colors"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
                <span className="hidden sm:block">Back to movies</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  )
}
