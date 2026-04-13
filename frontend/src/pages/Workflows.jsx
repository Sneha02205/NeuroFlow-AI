import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { Plus, Play, Pause, Trash2, Edit2, Clock, Activity } from 'lucide-react'

function Workflows() {
  const [workflows, setWorkflows] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    fetchWorkflows()
  }, [filter])

  const fetchWorkflows = async () => {
    try {
      let url = '/api/v1/workflows'
      if (filter !== 'all') {
        url += `?status=${filter}`
      }
      const response = await api.get(url)
      setWorkflows(response.data.items || [])
    } catch (error) {
      console.error('Failed to fetch workflows:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleToggle = async (workflow) => {
    try {
      await api.post(`/api/v1/workflows/${workflow.id}/toggle`)
      fetchWorkflows()
    } catch (error) {
      console.error('Failed to toggle workflow:', error)
    }
  }

  const handleDelete = async (workflowId) => {
    if (!confirm('Are you sure you want to delete this workflow?')) return
    
    try {
      await api.delete(`/api/v1/workflows/${workflowId}`)
      fetchWorkflows()
    } catch (error) {
      console.error('Failed to delete workflow:', error)
    }
  }

  const handleExecute = async (workflowId) => {
    try {
      await api.post(`/api/v1/workflows/${workflowId}/execute`, {})
      alert('Workflow executed successfully!')
    } catch (error) {
      console.error('Failed to execute workflow:', error)
      alert('Failed to execute workflow')
    }
  }

  const getStatusColor = (status, isActive) => {
    if (!isActive) return 'bg-gray-100 text-gray-600'
    switch (status) {
      case 'active': return 'bg-green-100 text-green-700'
      case 'draft': return 'bg-yellow-100 text-yellow-700'
      case 'error': return 'bg-red-100 text-red-700'
      default: return 'bg-gray-100 text-gray-600'
    }
  }

  if (isLoading) {
    return <div className="text-center py-8">Loading workflows...</div>
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Workflows</h1>
        <Link to="/workflows/new" className="btn-primary flex items-center gap-2">
          <Plus size={20} />
          New Workflow
        </Link>
      </div>

      {/* Filter */}
      <div className="flex gap-2 mb-6">
        {['all', 'active', 'draft', 'paused'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filter === f
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-600 hover:bg-gray-100'
            }`}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      {/* Workflows List */}
      <div className="space-y-4">
        {workflows.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-gray-500 mb-4">No workflows yet. Create your first automation!</p>
            <Link to="/workflows/new" className="btn-primary inline-flex items-center gap-2">
              <Plus size={20} />
              Create Workflow
            </Link>
          </div>
        ) : (
          workflows.map((workflow) => (
            <div key={workflow.id} className="card">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-lg font-semibold text-gray-900">{workflow.name}</h3>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(workflow.status, workflow.is_active)}`}>
                      {workflow.is_active ? 'Active' : workflow.status}
                    </span>
                  </div>
                  
                  <p className="text-gray-600 mb-3">{workflow.description || 'No description'}</p>
                  
                  <div className="flex items-center gap-4 text-sm text-gray-500">
                    <span className="flex items-center gap-1">
                      <Activity size={16} />
                      {workflow.nodes?.length || 0} nodes
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock size={16} />
                      Trigger: {workflow.trigger_type || 'manual'}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleExecute(workflow.id)}
                    className="p-2 text-gray-400 hover:text-green-600 transition-colors"
                    title="Execute workflow"
                  >
                    <Play size={20} />
                  </button>
                  
                  <button
                    onClick={() => handleToggle(workflow)}
                    className={`p-2 transition-colors ${
                      workflow.is_active 
                        ? 'text-green-500 hover:text-yellow-500' 
                        : 'text-gray-400 hover:text-green-500'
                    }`}
                    title={workflow.is_active ? 'Pause workflow' : 'Activate workflow'}
                  >
                    {workflow.is_active ? <Pause size={20} /> : <Play size={20} />}
                  </button>
                  
                  <Link
                    to={`/workflows/${workflow.id}/edit`}
                    className="p-2 text-gray-400 hover:text-primary-600 transition-colors"
                    title="Edit workflow"
                  >
                    <Edit2 size={20} />
                  </Link>
                  
                  <button
                    onClick={() => handleDelete(workflow.id)}
                    className="p-2 text-gray-400 hover:text-red-600 transition-colors"
                    title="Delete workflow"
                  >
                    <Trash2 size={20} />
                  </button>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Info Card */}
      <div className="card mt-8 bg-blue-50 border border-blue-200">
        <h3 className="font-semibold text-blue-900 mb-2">What are Workflows?</h3>
        <p className="text-blue-800 text-sm">
          Workflows allow you to automate repetitive tasks. Create a sequence of steps that include 
          triggers, AI processing, and actions. Your workflows can run on schedules, respond to events, 
          or be triggered manually.
        </p>
      </div>
    </div>
  )
}

export default Workflows
