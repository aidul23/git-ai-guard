import React, { useState, useEffect } from 'react'
import './CommitsPage.css'

function CommitsPage() {
  const [analyses, setAnalyses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchAnalyses()
  }, [])

  const fetchAnalyses = async () => {
    try {
      setLoading(true)
      const response = await fetch('/api/analysis/commits?limit=100')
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

  const getBadgeClass = (label) => {
    if (!label) return 'badge'
    const normalized = label.toLowerCase().replace('_', '-')
    return `badge badge-${normalized}`
  }

  const formatLabel = (label) => {
    if (!label) return 'Unknown'
    return label.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
  }

  const formatDate = (timestamp) => {
    if (!timestamp) return 'N/A'
    try {
      return new Date(timestamp).toLocaleString()
    } catch {
      return timestamp
    }
  }

  const parseClaims = (claimsJson) => {
    if (!claimsJson) return []
    try {
      return JSON.parse(claimsJson)
    } catch {
      return []
    }
  }

  if (loading) {
    return <div className="loading">Loading commit analyses...</div>
  }

  if (error) {
    return <div className="error">Error: {error}</div>
  }

  return (
    <div className="commits-page">
      <div className="page-header">
        <h2>Commit Analyses</h2>
        <p>Review consistency between commit messages and code changes</p>
      </div>

      {analyses.length === 0 ? (
        <div className="empty-state">
          <h3>No analyses yet</h3>
          <p>Run <code>git-ai check-commit</code> to analyze commits</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th>Commit SHA</th>
                <th>Message</th>
                <th>Consistency</th>
                <th>Unsupported Claims</th>
                <th>Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {analyses.map((analysis) => {
                const unsupportedClaims = parseClaims(analysis.unsupported_claims)
                return (
                  <tr key={analysis.id}>
                    <td>
                      <code>{analysis.commit_sha ? analysis.commit_sha.substring(0, 8) : 'N/A'}</code>
                    </td>
                    <td>
                      <div className="commit-message" title={analysis.message}>
                        {analysis.message || 'N/A'}
                      </div>
                    </td>
                    <td>
                      <span className={getBadgeClass(analysis.consistency_label)}>
                        {formatLabel(analysis.consistency_label)}
                      </span>
                    </td>
                    <td>
                      {unsupportedClaims.length > 0 ? (
                        <ul style={{ margin: 0, paddingLeft: '1.5rem' }}>
                          {unsupportedClaims.map((claim, idx) => (
                            <li key={idx} style={{ fontSize: '0.875rem', color: '#dc3545' }}>
                              {claim}
                            </li>
                          ))}
                        </ul>
                      ) : (
                        <span style={{ color: '#666' }}>None</span>
                      )}
                    </td>
                    <td>{formatDate(analysis.timestamp)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default CommitsPage

