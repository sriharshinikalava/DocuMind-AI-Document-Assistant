
import { useRef, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function App() {
  const fileInputRef = useRef(null)

  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [uploaded, setUploaded] = useState(false)
  const [documentInfo, setDocumentInfo] = useState(null)
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [asking, setAsking] = useState(false)
  const [error, setError] = useState('')

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0]

    if (!selectedFile) return

    if (
      selectedFile.type !== 'application/pdf' &&
      !selectedFile.name.toLowerCase().endsWith('.pdf')
    ) {
      setError('Please select a PDF file.')
      event.target.value = ''
      return
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      setError('File size must be below 10 MB.')
      event.target.value = ''
      return
    }

    setFile(selectedFile)
    setError('')
  }

  const handleUpload = async () => {
    if (!file || uploading || asking) return

    setUploading(true)
    setError('')

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}/documents/upload`, {
        method: 'POST',
        body: formData,
      })

      const result = await response.json()

      if (!response.ok) {
        throw new Error(result.detail || 'Document upload failed.')
      }

      // Update frontend only after successful backend upload
      setUploaded(true)
      setDocumentInfo(result)
      setMessages([])
      setQuestion('')
      setFile(null)

      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }

    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setUploading(false)
    }
  }

  const handleAsk = async (event) => {
    event.preventDefault()

    const userQuestion = question.trim()

    if (!userQuestion || asking || !uploaded) return

    setMessages((previous) => [
      ...previous,
      { role: 'user', content: userQuestion },
    ])

    setQuestion('')
    setAsking(true)
    setError('')

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: userQuestion }),
      })

      const result = await response.json()

      if (!response.ok) {
        throw new Error(result.detail || 'Could not get an answer.')
      }

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: result.answer,
          sources: result.sources || [],
        },
      ])

    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setAsking(false)
    }
  }

  const startNewChat = () => {
    setMessages([])
    setQuestion('')
    setError('')
  }

  const handleNewDocument = () => {
    setFile(null)
    setUploaded(false)
    setDocumentInfo(null)
    setMessages([])
    setQuestion('')
    setError('')

    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">✦</div>
          <div>
            <h2>DocuMind</h2>
            <span>AI DOCUMENT ASSISTANT</span>
          </div>
        </div>

        <button className="new-chat-btn" onClick={startNewChat}>
          <span>＋</span> New conversation
        </button>

        <div className="sidebar-section">
          <p className="section-label">WORKSPACE</p>

          <div className="nav-item active">
            <span>▤</span> Document chat
          </div>

          <div className="nav-item">
            <span>◷</span> Recent activity
          </div>
        </div>

        <div className="sidebar-section document-section">
          <div className="section-heading">
            <p className="section-label">YOUR DOCUMENT</p>
            <span className="document-count">{uploaded ? '1' : '0'}</span>
          </div>

          {uploaded && documentInfo ? (
            <div className="document-card">
              <div className="pdf-icon">PDF</div>
              <div className="document-details">
                <strong>{documentInfo.filename}</strong>
                <span>{documentInfo.pages_processed} pages</span>
              </div>
              <span className="status-dot" />
            </div>
          ) : (
            <div className="empty-documents">
              <span>▧</span>
              <p>No documents uploaded yet</p>
            </div>
          )}
        </div>

        <div className="sidebar-bottom">
          <div className="backend-status">
            <span className="status-dot" />
            <span>AI workspace</span>
            <span className="online-label">READY</span>
          </div>

          <div className="profile">
            <div className="avatar">AI</div>
            <div>
              <strong>Personal workspace</strong>
              <span>AI Document Assistant</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div>
            <p className="breadcrumb">Workspace / Document chat</p>
            <h3>Document Assistant</h3>
          </div>

          <div className="topbar-right">
            <span className="secure-label">✧ AI powered</span>
            <div className="top-avatar">H</div>
          </div>
        </header>

        <div className="content-area">
          <div className="welcome-section">
            <div className="welcome-icon">✦</div>
            <p className="eyebrow">YOUR PERSONAL AI RESEARCH PARTNER</p>
            <h1>
              Understand your documents<br />
              <span>with a little help from AI.</span>
            </h1>
            <p className="welcome-description">
              Upload a PDF, ask questions, and get clear answers
              backed by references from your document.
            </p>
          </div>

          <section className="upload-panel">
            <div className="panel-heading">
              <div>
                <h3>Upload your document</h3>
                <p>Start by adding a PDF to your workspace.</p>
              </div>
              <span className="file-limit">PDF · MAX 10 MB</span>
            </div>

            <div
              className={`drop-zone ${file ? 'has-file' : ''}`}
              onClick={() => !uploading && fileInputRef.current?.click()}
              onDragOver={(event) => event.preventDefault()}
              onDrop={(event) => {
                event.preventDefault()

                if (uploading || asking) return

                const droppedFile = event.dataTransfer.files?.[0]

                if (droppedFile) {
                  handleFileChange({
                    target: {
                      files: [droppedFile],
                      value: '',
                    },
                  })
                }
              }}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,application/pdf"
                hidden
                disabled={uploading || asking}
                onChange={handleFileChange}
              />

              <div className="upload-icon">↑</div>

              <div className="drop-text">
                <strong>
                  {file
                    ? file.name
                    : 'Click to browse or drag your PDF here'}
                </strong>
                <span>
                  {file
                    ? `${(file.size / (1024 * 1024)).toFixed(2)} MB · PDF document`
                    : 'Choose a PDF file from your computer'}
                </span>
              </div>

              <button
                type="button"
                className="browse-btn"
                disabled={uploading || asking}
                onClick={(event) => {
                  event.stopPropagation()
                  fileInputRef.current?.click()
                }}
              >
                Browse files
              </button>
            </div>

            <div className="upload-footer">
              <span>♧ Your documents stay in your workspace.</span>

              <button
                className="upload-btn"
                onClick={handleUpload}
                disabled={!file || uploading || asking}
              >
                {uploading
                  ? 'Processing...'
                  : 'Upload document  →'}
              </button>
            </div>

            {uploaded && documentInfo && (
              <div className="success-message">
                <span>✓</span>
                <div>
                  <strong>{documentInfo.message}</strong>
                  <p>
                    {documentInfo.pages_processed} pages processed ·{' '}
                    {documentInfo.chunks_created} chunks created
                  </p>
                </div>
                <button
                  type="button"
                  onClick={handleNewDocument}
                  disabled={asking}
                >
                  Replace PDF
                </button>
              </div>
            )}
          </section>

          <section className="chat-panel">
            <div className="chat-heading">
              <div>
                <h3>Ask your document</h3>
                <p>
                  {uploaded
                    ? 'Ask anything and let AI find the answer.'
                    : 'Upload a PDF to start asking questions.'}
                </p>
              </div>
              <span className="rag-badge">✦ RAG ENABLED</span>
            </div>

            <div className="chat-messages">
              {messages.length === 0 ? (
                <div className="chat-empty">
                  <div className="chat-empty-icon">✧</div>
                  <strong>Your conversation starts here</strong>
                  <p>
                    {uploaded
                      ? 'Try asking about the objectives, methodology, advantages or conclusion of your PDF.'
                      : 'Upload your PDF first, then ask questions about its content.'}
                  </p>

                  {uploaded && (
                    <div className="suggestion-list">
                      {[
                        'What are the main objectives?',
                        'Explain the methodology.',
                        'What is the conclusion?',
                      ].map((suggestion) => (
                        <button
                          key={suggestion}
                          onClick={() => setQuestion(suggestion)}
                        >
                          {suggestion} <span>↗</span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                messages.map((message, index) => (
                  <div className={`message ${message.role}`} key={index}>
                    <div className="message-avatar">
                      {message.role === 'user' ? 'H' : '✦'}
                    </div>

                    <div className="message-content">
                      <span className="message-author">
                        {message.role === 'user' ? 'You' : 'AI Assistant'}
                      </span>

                      <p>{message.content}</p>

                      {message.sources?.length > 0 && (
                        <div className="sources">
                          <strong>Source references</strong>

                          {message.sources.map((source, sourceIndex) => (
                            <details key={sourceIndex}>
                              <summary>
                                {source.filename} · Page {source.page}
                              </summary>
                              <p>{source.text}</p>
                            </details>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                ))
              )}

              {asking && (
                <div className="thinking">
                  <div className="message-avatar">✦</div>
                  <div>
                    <strong>AI is thinking...</strong>
                    <div className="typing-dots">
                      <i /><i /><i />
                    </div>
                  </div>
                </div>
              )}
            </div>

            <form className="question-form" onSubmit={handleAsk}>
              <input
                type="text"
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder={
                  uploaded
                    ? 'Ask a question about your document...'
                    : 'Upload a PDF to start chatting...'
                }
                disabled={!uploaded || asking || uploading}
              />

              <button
                type="submit"
                disabled={!uploaded || !question.trim() || asking || uploading}
              >
                ↑
              </button>
            </form>

            <p className="chat-disclaimer">
              AI-generated responses may need verification.
              Check source references for context.
            </p>
          </section>

          {error && (
            <div className="error-message">
              <span>!</span> {error}
              <button onClick={() => setError('')}>×</button>
            </div>
          )}
        </div>

        <footer className="page-footer">
          <span>DocuMind · AI Document Assistant</span>
          <span>Built with React + FastAPI</span>
        </footer>
      </main>
    </div>
  )
}

export default App
