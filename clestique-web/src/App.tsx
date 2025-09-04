import './App.css'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Chat from './pages/Chat'
import Voice from './pages/Voice'
import Profile from './pages/Profile'
import NavBar from './components/NavBar'

function App() {
  return (
    <BrowserRouter>
      <NavBar />
      <main className="container">
        <Routes>
          <Route path="/" element={<Chat />} />
          <Route path="/voice" element={<Voice />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="*" element={<Chat />} />
        </Routes>
      </main>
    </BrowserRouter>
  )
}

export default App
