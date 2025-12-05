import React, { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom'
import CommitsPage from './pages/CommitsPage'
import StoriesPage from './pages/StoriesPage'
import './App.css'

function Navigation() {
  const location = useLocation()
  
  return (
    <nav className="navbar">
      <div className="nav-container">
        <h1 className="nav-title">git-ai-guard</h1>
        <div className="nav-links">
          <Link 
            to="/" 
            className={location.pathname === '/' ? 'active' : ''}
          >
            Commits
          </Link>
          <Link 
            to="/stories" 
            className={location.pathname === '/stories' ? 'active' : ''}
          >
            Stories
          </Link>
        </div>
      </div>
    </nav>
  )
}

function App() {
  return (
    <Router>
      <div className="app">
        <Navigation />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<CommitsPage />} />
            <Route path="/stories" element={<StoriesPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App

