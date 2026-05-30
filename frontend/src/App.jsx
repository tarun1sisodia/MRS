import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { useUser } from './hooks/useUser'
import { useFeedback } from './hooks/useFeedback'
import { Navbar } from './components/Navbar'
import { HomePage } from './pages/HomePage'
import { MovieDetailPage } from './pages/MovieDetailPage'

function App() {
  const { userId, loading: userLoading } = useUser()
  const { feedback, submitFeedback, likedCount, totalCount } = useFeedback(
    userLoading ? null : userId
  )

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-cinema-black">
        <Navbar likedCount={likedCount} totalCount={totalCount} />
        <Routes>
          <Route
            path="/"
            element={
              <HomePage userId={userId} feedback={feedback} />
            }
          />
          <Route
            path="/movie/:id"
            element={
              <MovieDetailPage
                userId={userId}
                feedback={feedback}
                onReact={submitFeedback}
              />
            }
          />
          <Route
            path="*"
            element={
              <div className="flex flex-col items-center justify-center min-h-[60vh] text-center">
                <div className="text-6xl mb-4">🎬</div>
                <h2 className="font-display text-2xl text-white mb-2">Page Not Found</h2>
                <a href="/" className="text-cinema-gold hover:underline">
                  Back to movies
                </a>
              </div>
            }
          />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
