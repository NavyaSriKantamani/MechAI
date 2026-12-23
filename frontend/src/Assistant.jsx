
import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import remarkMath from 'remark-math'
import rehypeKatex from 'rehype-katex'

import {
  MessageSquare,
  Plus,
  ArrowRight,
  LoaderCircle,
  Sparkles,
  Copy,
  Check,
  Calculator,
  Activity,
  Trash2,
  Clock
} from 'lucide-react'

import 'katex/dist/katex.min.css'

const API_URL = `${import.meta.env.VITE_API_URL}/api`

const suggestions = [
  'Calculate stress for 1000 N force and 100 mm2 area',
  "Explain Young's modulus with an example",
  'What is factor of safety?'
]

function formatContent(content) {
  if (typeof content !== 'string') {
    return JSON.stringify(content, null, 2)
  }

  let formatted = content.trim()

  if (
    (formatted.startsWith('{') && formatted.endsWith('}')) ||
    (formatted.startsWith('[') && formatted.endsWith(']'))
  ) {
    try {
      const parsed = JSON.parse(formatted)

      if (typeof parsed === 'object' && parsed !== null) {
        return '```json\n' + JSON.stringify(parsed, null, 2) + '\n```'
      }
    } catch {
      // Continue with Markdown formatting.
    }
  }

  formatted = formatted
    .replace(/\\\[/g, '$$')
    .replace(/\\\]/g, '$$')
    .replace(/\\\(/g, '$')
    .replace(/\\\)/g, '$')

  formatted = formatted.replace(
    /^\s*\[\s*$(.*?)^\s*\]\s*$/gms,
    (_, equation) => `\n$$\n${equation.trim()}\n$$\n`
  )

  return formatted
}

function formatNumber(value) {
  if (typeof value !== 'number' || !Number.isFinite(value)) {
    return String(value)
  }

  return value.toLocaleString(undefined, {
    maximumFractionDigits: 6
  })
}

function formatLabel(key) {
  const labels = {
    force: 'Applied Force',
    area: 'Cross-sectional Area',
    change_length: 'Change in Length',
    original_length: 'Original Length',
    stress: 'Stress',
    strain: 'Strain',
    failure_strength: 'Failure Strength',
    working_stress: 'Working Stress',
    deflection: 'Deflection'
  }

  return labels[key] ||
    key.replace(/_/g, ' ').replace(/\b\w/g, letter => letter.toUpperCase())
}

function CalculationCard({ calculation }) {
  if (!calculation) return null

  const inputs = calculation.inputs || {}

  const inputRows = Object.entries(inputs)
    .filter(([key]) => !key.endsWith('_unit'))
    .map(([key, value]) => {
      const unit = inputs[`${key}_unit`]

      return {
        label: formatLabel(key),
        value: formatNumber(value),
        unit: unit || ''
      }
    })

  const unitDisplay = {
    mm2: 'mm²',
    m2: 'm²'
  }

  const resultUnit = unitDisplay[calculation.unit] || calculation.unit

  return (
    <div className="calculation-result-card">
      <div className="calculation-card-header">
        <div className="calculation-card-icon">
          <Calculator size={19} />
        </div>

        <div>
          <span className="calculation-card-label">
            CALCULATION RESULT
          </span>

          <h3>{calculation.calculator}</h3>
        </div>

        <div className="calculation-success">
          <Check size={14} />
          Calculated
        </div>
      </div>

      <div className="calculation-card-body">
        <div className="calculation-section">
          <h4>Input Parameters</h4>

          <div className="calculation-input-grid">
            {inputRows.map((item, index) => (
              <div className="calculation-input-item" key={index}>
                <span>{item.label}</span>
                <strong>{item.value} {item.unit}</strong>
              </div>
            ))}
          </div>
        </div>

        <div className="calculation-section">
          <h4>Formula</h4>
          <div className="calculation-formula">
            {calculation.formula}
          </div>
        </div>

        <div className="calculation-section">
          <h4>Substitution</h4>
          <div className="calculation-substitution">
            {calculation.substitution}
          </div>
        </div>

        <div className="calculation-final-result">
          <div className="calculation-result-heading">
            <Activity size={17} />
            Final Result
          </div>

          <div className="calculation-result-value">
            {formatNumber(calculation.result)}
            <span>{resultUnit}</span>
          </div>

          {calculation.percentage !== undefined && (
            <p>
              Percentage: {formatNumber(calculation.percentage)}%
            </p>
          )}
        </div>
      </div>
    </div>
  )
}

function getErrorMessage(error) {
  if (!error.response) {
    return 'Unable to connect to MechAI. Please check whether the backend is running.'
  }

  const detail = error.response.data?.detail

  if (typeof detail === 'string' && detail.trim()) {
    return detail
  }

  if (detail && typeof detail === 'object') {
    if (typeof detail.message === 'string') return detail.message
    if (typeof detail.error === 'string') return detail.error
  }

  const status = error.response.status

  if (status === 400) {
    return 'Invalid request. Please check your message and try again.'
  }

  if (status === 404) {
    return 'This conversation could not be found.'
  }

  if (status === 422) {
    return 'The request contains invalid data. Please check your input.'
  }

  if (status === 502 || status === 503) {
    return 'The AI service is temporarily unavailable. Please try again later.'
  }

  if (status >= 500) {
    return 'A server error occurred. Please try again.'
  }

  return 'Something went wrong. Please try again.'
}

function formatDate(dateString) {
  if (!dateString) return ''

  const date = new Date(dateString)

  if (Number.isNaN(date.getTime())) return ''

  const today = new Date()
  const yesterday = new Date()
  yesterday.setDate(today.getDate() - 1)

  if (date.toDateString() === today.toDateString()) {
    return 'Today'
  }

  if (date.toDateString() === yesterday.toDateString()) {
    return 'Yesterday'
  }

  return date.toLocaleDateString()
}

function Assistant() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [copiedIndex, setCopiedIndex] = useState(null)

  const [conversationId, setConversationId] = useState(null)
  const [conversations, setConversations] = useState([])
  const [historyLoading, setHistoryLoading] = useState(true)
  const [openingConversation, setOpeningConversation] = useState(false)

  const messagesEndRef = useRef(null)
const inputRef = useRef(null)
const chatAreaRef = useRef(null)

  // =========================================
  // LOAD CONVERSATION HISTORY
  // =========================================

  const fetchHistory = async () => {
    try {
      const response = await axios.get(
        `${API_URL}/conversations`
      )

      setConversations(response.data.conversations || [])

    } catch (error) {
      console.error('Unable to load chat history:', error)
    } finally {
      setHistoryLoading(false)
    }
  }

  useEffect(() => {
    fetchHistory()
  }, [])

  // =========================================
  // AUTO SCROLL
  // =========================================

  useEffect(() => {
  const chatArea = chatAreaRef.current

  if (chatArea) {
    chatArea.scrollTo({
      top: chatArea.scrollHeight,
      behavior: 'smooth'
    })
  }
}, [messages, loading])

  // =========================================
  // SEND MESSAGE
  // =========================================

  const handleSend = async (text = input) => {
    const userMessage = text.trim()

    if (!userMessage || loading || openingConversation) return

    const updatedMessages = [
      ...messages,
      {
        role: 'user',
        content: userMessage
      }
    ]

    setMessages(updatedMessages)
    setInput('')
    setLoading(true)

    try {
      const response = await axios.post(
        `${API_URL}/assistant/chat`,
        {
          messages: updatedMessages.map(message => ({
            role: message.role,
            content: message.content
          })),

          conversation_id: conversationId
        }
      )

      const returnedConversationId = response.data.conversation_id

      setConversationId(returnedConversationId)

      setMessages(previous => [
        ...previous,
        {
          role: 'assistant',
          content: formatContent(response.data.reply),
          calculation: response.data.calculation || null
        }
      ])

      await fetchHistory()

    } catch (error) {
      console.error('AI Assistant error:', error)

      setMessages(previous => [
        ...previous,
        {
          role: 'assistant',
          content: `**Connection Error**\n\n${getErrorMessage(error)}`
        }
      ])

    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  // =========================================
  // START NEW CONVERSATION
  // =========================================

  const handleNewConversation = () => {
    if (loading || openingConversation) return

    setMessages([])
    setConversationId(null)
    setInput('')
    inputRef.current?.focus()
  }

  // =========================================
  // OPEN SAVED CONVERSATION
  // =========================================

  const handleOpenConversation = async (id) => {
    if (loading || openingConversation) return

    setOpeningConversation(true)

    try {
      const response = await axios.get(
        `${API_URL}/conversations/${id}`
      )

      const conversation = response.data.conversation

      setConversationId(conversation.id)

      setMessages(
        conversation.messages.map(message => ({
          role: message.role,
          content: message.role === 'assistant'
            ? formatContent(message.content)
            : message.content
        }))
      )

      setInput('')

    } catch (error) {
      console.error('Unable to open conversation:', error)
      alert(getErrorMessage(error))

    } finally {
      setOpeningConversation(false)
      inputRef.current?.focus()
    }
  }

  // =========================================
  // DELETE CONVERSATION
  // =========================================

  const handleDeleteConversation = async (id) => {
    if (loading || openingConversation) return

    const confirmed = window.confirm(
      'Are you sure you want to delete this conversation?'
    )

    if (!confirmed) return

    try {
      await axios.delete(
        `${API_URL}/conversations/${id}`
      )

      setConversations(previous =>
        previous.filter(item => item.id !== id)
      )

      if (conversationId === id) {
        setMessages([])
        setConversationId(null)
      }

    } catch (error) {
      console.error('Unable to delete conversation:', error)
      alert(getErrorMessage(error))
    }
  }

  // =========================================
  // COPY RESPONSE
  // =========================================

  const handleCopy = async (content, index) => {
    try {
      await navigator.clipboard.writeText(content)

      setCopiedIndex(index)

      setTimeout(() => {
        setCopiedIndex(null)
      }, 1500)

    } catch (error) {
      console.error('Copy failed:', error)
    }
  }

  // =========================================
  // RENDER
  // =========================================

  return (
    <div className="assistant-page">

      <aside className="assistant-sidebar">

        <button
          className="new-chat-btn"
          onClick={handleNewConversation}
          disabled={loading || openingConversation}
        >
          <Plus size={18} />
          New conversation
        </button>

        <div className="history-heading">
          <Clock size={15} />
          <span>Recents</span>
        </div>

        <div className="conversation-list">

          {historyLoading ? (

            <div className="history-empty">
              <LoaderCircle size={16} className="loading-icon" />
              Loading history...
            </div>

          ) : conversations.length === 0 ? (

            <div className="history-empty">
              Your conversations will appear here.
            </div>

          ) : (

            conversations.map(conversation => (

              <div
                key={conversation.id}
                className={`conversation-item ${
                  conversationId === conversation.id ? 'active' : ''
                }`}
              >

                <button
                  className="conversation-open-btn"
                  onClick={() => handleOpenConversation(conversation.id)}
                  disabled={loading || openingConversation}
                  title={conversation.title}
                >
                  <MessageSquare size={15} />

                  <span className="conversation-title">
                    {conversation.title}
                  </span>
                </button>

                <button
                  className="conversation-delete-btn"
                  onClick={() => handleDeleteConversation(conversation.id)}
                  disabled={loading || openingConversation}
                  title="Delete conversation"
                >
                  <Trash2 size={15} />
                </button>

                <span className="conversation-date">
                  {formatDate(conversation.updated_at)}
                </span>

              </div>

            ))

          )}

        </div>

        <div className="assistant-sidebar-bottom">
          <Sparkles size={17} />
          <span>Powered by MechAI</span>
        </div>

      </aside>

      <main className="assistant-main">

        <div className="assistant-header">

          <div>
            <h2>AI Engineering Assistant</h2>
            
          </div>

          <div className="assistant-status">
            <span className="status-dot"></span>
            AI Assistant
          </div>

        </div>

        <div className="assistant-chat-area" ref={chatAreaRef}>

          {openingConversation ? (

            <div className="history-loading-screen">
              <LoaderCircle size={25} className="loading-icon" />
              <p>Opening conversation...</p>
            </div>

          ) : messages.length === 0 ? (

            <div className="assistant-welcome">

              

              <h1>How can I help you today?</h1>

              <p>
                Ask MechAI about mechanical engineering concepts,
                formulas, numerical problems and calculations.
              </p>

              <div className="assistant-suggestions">

                {suggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    className="suggestion-card"
                    onClick={() => handleSend(suggestion)}
                    disabled={loading}
                  >
                    <span>{suggestion}</span>
                    <ArrowRight size={17} />
                  </button>
                ))}

              </div>

            </div>

          ) : (

            <div className="assistant-messages">

              {messages.map((message, index) => (

                <div
                  key={index}
                  className={`assistant-message ${message.role}`}
                >

                  <div className="message-avatar">
                    {message.role === 'assistant'
                      ? <Sparkles size={18} />
                      : 'You'}
                  </div>

                  <div className="message-content">

                    <div className="message-topline">

                      <span className="message-sender">
                        {message.role === 'assistant' ? 'MechAI' : 'You'}
                      </span>

                      {message.role === 'assistant' && (
                        <button
                          className="message-copy-btn"
                          onClick={() => handleCopy(message.content, index)}
                          title="Copy response"
                        >
                          {copiedIndex === index
                            ? <Check size={15} />
                            : <Copy size={15} />}
                        </button>
                      )}

                    </div>

                    <div className="message-text">

                      {message.role === 'assistant' ? (

                        <ReactMarkdown
                          remarkPlugins={[remarkGfm, remarkMath]}
                          rehypePlugins={[rehypeKatex]}
                          components={{
                            pre({ children }) {
                              return (
                                <div className="code-result">
                                  {children}
                                </div>
                              )
                            },

                            code({ children, className }) {
                              const isBlock = className?.includes('language-')

                              if (isBlock) {
                                return (
                                  <code className={className}>
                                    {children}
                                  </code>
                                )
                              }

                              return (
                                <code className="inline-code">
                                  {children}
                                </code>
                              )
                            }
                          }}
                        >
                          {message.content}
                        </ReactMarkdown>

                      ) : (

                        <p>{message.content}</p>

                      )}

                    </div>

                    {message.role === 'assistant' && message.calculation && (
                      <CalculationCard
                        calculation={message.calculation}
                      />
                    )}

                  </div>

                </div>

              ))}

              {loading && (
                <div className="assistant-message assistant">

                  <div className="message-avatar">
                    <Sparkles size={18} />
                  </div>

                  <div className="message-content">

                    <span className="message-sender">MechAI</span>

                    <div className="typing-indicator">
                      <LoaderCircle
                        size={17}
                        className="loading-icon"
                      />
                      Analyzing your engineering problem...
                    </div>

                  </div>

                </div>
              )}

              <div ref={messagesEndRef} />

            </div>

          )}

        </div>

        <div className="assistant-input-area">

          <div className="assistant-input-wrapper">

            <textarea
              ref={inputRef}
              value={input}
              onChange={event => setInput(event.target.value)}
              onKeyDown={event => {
                if (event.key === 'Enter' && !event.shiftKey) {
                  event.preventDefault()
                  handleSend()
                }
              }}
              placeholder="Ask MechAI anything about mechanical engineering..."
              rows={1}
              disabled={loading || openingConversation}
            />

            <button
              className="assistant-send-btn"
              onClick={() => handleSend()}
              disabled={!input.trim() || loading || openingConversation}
            >
              {loading
                ? <LoaderCircle size={19} className="loading-icon" />
                : <ArrowRight size={19} />}
            </button>

          </div>

          

        </div>

      </main>

    </div>
  )
}

export default Assistant
