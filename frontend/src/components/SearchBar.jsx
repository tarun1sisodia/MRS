import { useState, useEffect, useRef } from 'react'

export function SearchBar({ onSearch, initialValue = '' }) {
  const [value, setValue] = useState(initialValue)
  const debounceRef = useRef(null)

  useEffect(() => {
    setValue(initialValue)
  }, [initialValue])

  const handleChange = (e) => {
    const v = e.target.value
    setValue(v)
    clearTimeout(debounceRef.current)
    debounceRef.current = setTimeout(() => {
      onSearch(v)
    }, 350)
  }

  const handleClear = () => {
    setValue('')
    onSearch('')
  }

  return (
    <div className="relative w-full max-w-xl">
      <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
        <svg className="w-5 h-5 text-cinema-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
      </div>

      <input
        type="text"
        value={value}
        onChange={handleChange}
        placeholder="Search movies..."
        className="
          w-full pl-12 pr-12 py-3 rounded-xl
          bg-cinema-card border border-cinema-border
          text-gray-200 placeholder-cinema-muted
          font-body text-sm
          focus:outline-none focus:border-cinema-gold/60 focus:ring-1 focus:ring-cinema-gold/30
          transition-all duration-200
        "
      />

      {value && (
        <button
          onClick={handleClear}
          className="absolute inset-y-0 right-4 flex items-center text-cinema-muted hover:text-cinema-gold transition-colors"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      )}
    </div>
  )
}
