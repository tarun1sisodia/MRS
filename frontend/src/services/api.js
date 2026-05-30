const BASE_URL = '/api'

async function request(path, options = {}) {
  const url = `${BASE_URL}${path}`
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: 'An error occurred' }))
    throw new Error(errorData.detail || `HTTP ${response.status}`)
  }

  return response.json()
}

export const api = {
  // Movies
  getMovies: (params = {}) => {
    const qs = new URLSearchParams()
    if (params.search) qs.set('search', params.search)
    if (params.genre) qs.set('genre', params.genre)
    if (params.limit) qs.set('limit', params.limit)
    if (params.offset) qs.set('offset', params.offset)
    const query = qs.toString()
    return request(`/movies${query ? `?${query}` : ''}`)
  },

  getMovie: (id) => request(`/movies/${id}`),

  getSimilarMovies: (id, n = 6) => request(`/movies/${id}/similar?n=${n}`),

  // Users
  createUser: () => request('/users', { method: 'POST' }),

  getUser: (userId) => request(`/users/${userId}`),

  // Feedback
  postFeedback: (userId, movieId, reaction) =>
    request('/feedback', {
      method: 'POST',
      body: JSON.stringify({ user_id: userId, movie_id: movieId, reaction }),
    }),

  getUserFeedback: (userId) => request(`/feedback/${userId}`),

  // Recommendations
  getRecommendations: (userId, n = 10) =>
    request(`/recommendations/${userId}?n=${n}`),

  // Health
  health: () => request('/health'),
}
