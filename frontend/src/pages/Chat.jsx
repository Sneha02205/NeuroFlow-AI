import { useState, useEffect, useRef } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { Send, Plus, MessageSquare, Clock, Trash2, Bot, User } from 'lucide-react'
import { format } from 'date-fns'

function Chat() {
  const [sessions, setSessions] = useState([])
  const [currentSession, setCurrentSession] = useState(null)
  const [messages, setMessages] = useState([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isSending, setIsSending] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    fetchSessions()
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const fetchSessions = async () => {
    try {
      const response = await api.get('/api/v1/chat/sessions')
      setSessions(response.data || [])
    } catch (error) {
      console.error('Failed to fetch sessions:', error)
    }
  }

  const fetchMessages = async (sessionId) => {
    try {
      const response = await api.get(`/api/v1/chat/sessions/${sessionId}/messages`)
      setMessages(response.data || [])
    } catch (error) {
      console.error('Failed to fetch messages:', error)
    }
  }

  const selectSession = async (session) => {
    setCurrentSession(session)
    await fetchMessages(session.id)
  }

  const createNewSession = async () => {
    try {
      const response = await api.post('/api/v1/chat/sessions', { title: 'New Chat' })
      const newSession = response.data
      setSessions([newSession, ...sessions])
      setCurrentSession(newSession)
      setMessages([])
    } catch (error) {
      console.error('Failed to create session:', error)
    }
  }

  const deleteSession = async (sessionId) => {
    if (!confirm('Delete this chat session?')) return
    
    try {
      await api.delete(`/api/v1/chat/sessions/${sessionId}`)
      setSessions(sessions.filter(s => s.id !== sessionId))
      if (currentSession?.id === sessionId) {
        setCurrentSession(null)
        setMessages([])
      }
    } catch (error) {
      console.error('Failed to delete session:', error)
    }
  }

  const sendMessage = async (e) => {
    e.preventDefault()
    if (!inputMessage.trim() || isSending) return

    const messageText = inputMessage.trim()
    setInputMessage('')
    setIsSending(true)

    // Optimistically add user message
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: messageText,
      created_at: new Date().toISOString()
    }
    setMessages(prev => [...prev, userMessage])

    try {
      const response = await api.post('/api/v1/chat/send', {
        message: messageText,
        session_id: currentSession?.id
      })

      const { message, session, actions } = response.data

      // Update session if new
      if (!currentSession) {
        setCurrentSession(session)
        setSessions(prev => [session, ...prev])
      }

      // Add AI response
      setMessages(prev => [...prev, message])

      // Execute actions if any
      if (actions && actions.length > 0) {
        for (const action of actions) {
          if (action.result?.status === 'success') {
            // Show success message for action
            setMessages(prev => [...prev, {
              id: Date.now() + Math.random(),
              role: 'assistant',
              content: `✓ Action completed: ${action.action.action_type}`,
              created_at: new Date().toISOString()
            }])
          }
        }
      }
    } catch (error) {
      console.error('Failed to send message:', error)
      setMessages(prev => [...prev, {
        id: Date.now(),
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        created_at: new Date().toISOString()
      }])
    } finally {
      setIsSending(false)
    }
  }

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const quickPrompts = [
    'Plan my day',
    'Create a task for tomorrow',
    'What are my pending tasks?',
    'Create a workflow for daily reminders',
    "What's the weather like today?"
  ]

  return (
    <div className="h-[calc(100vh-8rem)] flex gap-6">
      {/* Sidebar - Chat Sessions */}
      <div className="w-80 bg-white rounded-lg shadow-md flex flex-col">
        <div className="p-4 border-b flex items-center justify-between">
          <h2 className="font-semibold text-gray-900">Chat History</h2>
          <button
            onClick={createNewSession}
            className="p-2 bg-primary-50 text-primary-600 rounded-lg hover:bg-primary-100 transition-colors"
          >
            <Plus size={20} />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-2 space-y-1">
          {sessions.length === 0 ? (
            <p className="text-center text-gray-500 py-4 text-sm">No chat sessions yet</p>
          ) : (
            sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => selectSession(session)}
                className={`flex items-center gap-3 p-3 rounded-lg cursor-pointer transition-colors ${
                  currentSession?.id === session.id
                    ? 'bg-primary-50 border border-primary-200'
                    : 'hover:bg-gray-50'
                }`}
              >
                <MessageSquare size={18} className="text-gray-400 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 truncate">
                    {session.title || 'Untitled Chat'}
                  </p>
                  <p className="text-xs text-gray-500 flex items-center gap-1">
                    <Clock size={12} />
                    {format(new Date(session.updated_at), 'MMM d, h:mm a')}
                  </p>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    deleteSession(session.id)
                  }}
                  className="p-1 text-gray-400 hover:text-red-500 transition-colors"
                >
                  <Trash2 size={16} />
                </button>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Chat Area */}
      <div className="flex-1 bg-white rounded-lg shadow-md flex flex-col">
        {currentSession || messages.length > 0 ? (
          <>
            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {messages.length === 0 && (
                <div className="text-center py-8">
                  <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <Bot size={32} className="text-primary-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    AI Workflow Assistant
                  </h3>
                  <p className="text-gray-500 mb-6">
                    I can help you manage tasks, create workflows, and answer questions.
                  </p>

                  {/* Quick Prompts */}
                  <div className="grid grid-cols-2 gap-2 max-w-md mx-auto">
                    {quickPrompts.map((prompt) => (
                      <button
                        key={prompt}
                        onClick={() => {
                          setInputMessage(prompt)
                        }}
                        className="p-3 bg-gray-50 hover:bg-gray-100 rounded-lg text-sm text-left transition-colors text-gray-700"
                      >
                        {prompt}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex gap-3 ${
                    message.role === 'user' ? 'flex-row-reverse' : ''
                  }`}
                >
                  <div
                    className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                      message.role === 'user'
                        ? 'bg-primary-100'
                        : 'bg-purple-100'
                    }`}
                  >
                    {message.role === 'user' ? (
                      <User size={16} className="text-primary-600" />
                    ) : (
                      <Bot size={16} className="text-purple-600" />
                    )}
                  </div>
                  <div
                    className={`max-w-[70%] px-4 py-3 rounded-2xl ${
                      message.role === 'user'
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-100 text-gray-900'
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{message.content}</p>
                    <p
                      className={`text-xs mt-1 ${
                        message.role === 'user' ? 'text-primary-200' : 'text-gray-500'
                      }`}
                    >
                      {format(new Date(message.created_at), 'h:mm a')}
                    </p>
                  </div>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <form onSubmit={sendMessage} className="p-4 border-t">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  placeholder="Type your message..."
                  className="flex-1 px-4 py-3 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  disabled={isSending}
                />
                <button
                  type="submit"
                  disabled={isSending || !inputMessage.trim()}
                  className="px-4 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  <Send size={20} />
                </button>
              </div>
            </form>
          </>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center text-center p-8">
            <div className="w-20 h-20 bg-primary-100 rounded-full flex items-center justify-center mb-4">
              <MessageSquare size={40} className="text-primary-600" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              Start a Conversation
            </h3>
            <p className="text-gray-500 mb-6 max-w-md">
              Chat with your AI assistant to manage tasks, create workflows, or get help with your work.
            </p>
            <button
              onClick={createNewSession}
              className="btn-primary flex items-center gap-2"
            >
              <Plus size={20} />
              New Chat
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default Chat
