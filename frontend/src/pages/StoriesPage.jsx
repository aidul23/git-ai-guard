import React, { useState, useEffect } from 'react'
import './StoriesPage.css'

function StoriesPage() {
  const [analyses, setAnalyses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchAnalyses()
  }, [])

  const fetchAnalyses = async () => {
    try {
      setLoading(true)
      const response = await fetch('/api/analysis/stories?limit=100')
      if (!response.ok) {
        throw new Error('Failed to fetch analyses')
      }
      const data = await response.json()
      setAnalyses(data.analyses || [])
      setError(null)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const parseTasks = (tasksJson) => {
    if (!tasksJson) return []
    try {
      return JSON.parse(tasksJson)
    } catch {
      return []
    }
  }

  const getTaskClass = (status) => {
    if (!status) return 'task-item'
    const normalized = status.toLowerCase().replace('_', '-')
    return `task-item task-${normalized}`
  }

  const formatStatus = (status) => {
    if (!status) return 'Unknown'
    return status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
  }

  const formatDate = (timestamp) => {
    if (!timestamp) return 'N/A'
    try {
      return new Date(timestamp).toLocaleString()
    } catch {
      return timestamp
    }
  }

  if (loading) {
    return <div className="loading">Loading story analyses...</div>
  }

  if (error) {
    return <div className="error">Error: {error}</div>
  }

  return (
    <div className="stories-page">
      <div className="page-header">
        <h2>Story Coverage Analyses</h2>
        <p>Review how well commits match story requirements</p>
      </div>

      {analyses.length === 0 ? (
        <div className="empty-state">
          <h3>No analyses yet</h3>
          <p>Run <code>git-ai check-story STORY-123 --text "..."</code> to analyze stories</p>
        </div>
      ) : (
        <div>
          {analyses.map((analysis) => {
            const tasks = parseTasks(analysis.tasks)
            const coverage = analysis.coverage_percentage || 0
            
            return (
              <div key={analysis.id} className="story-card">
                <div className="story-header">
                  <div>
                    <div className="story-id">{analysis.story_id}</div>
                    <div style={{ fontSize: '0.875rem', color: '#666', marginTop: '0.25rem' }}>
                      {formatDate(analysis.timestamp)}
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '1.5rem', fontWeight: '600', color: '#2c3e50' }}>
                      {coverage.toFixed(1)}%
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#666' }}>Coverage</div>
                  </div>
                </div>

                <div className="coverage-bar">
                  <div 
                    className="coverage-fill" 
                    style={{ width: `${Math.min(coverage, 100)}%` }}
                  >
                    {coverage > 10 && `${coverage.toFixed(1)}%`}
                  </div>
                </div>

                {tasks.length > 0 && (
                  <div style={{ marginTop: '1.5rem' }}>
                    <h3 style={{ marginBottom: '1rem', fontSize: '1.1rem' }}>Tasks</h3>
                    {tasks.map((task, idx) => (
                      <div key={idx} className={getTaskClass(task.status)}>
                        <div className="task-name">
                          {task.task}
                          <span 
                            className={`badge badge-${task.status?.toLowerCase().replace('_', '-')}`}
                            style={{ marginLeft: '0.5rem', fontSize: '0.75rem' }}
                          >
                            {formatStatus(task.status)}
                          </span>
                        </div>
                        {task.evidence && (
                          <div className="task-evidence">
                            Evidence: {task.evidence}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {analysis.summary && (
                  <div className="story-summary">
                    <strong>Summary:</strong> {analysis.summary}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default StoriesPage

