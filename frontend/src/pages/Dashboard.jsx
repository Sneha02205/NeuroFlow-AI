import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { 
  CheckSquare, 
  Workflow, 
  MessageSquare, 
  Clock, 
  AlertCircle,
  ArrowRight,
  TrendingUp
} from 'lucide-react'
import { format } from 'date-fns'

function Dashboard() {
  const [stats, setStats] = useState({
    totalTasks: 0,
    pendingTasks: 0,
    activeWorkflows: 0,
    recentChats: 0
  })
  const [recentTasks, setRecentTasks] = useState([])
  const [activeWorkflows, setActiveWorkflows] = useState([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const [tasksRes, workflowsRes] = await Promise.all([
        api.get('/api/v1/tasks?limit=5'),
        api.get('/api/v1/workflows?limit=5&is_active=true')
      ])

      const tasks = tasksRes.data.items || []
      const workflows = workflowsRes.data.items || []

      setStats({
        totalTasks: tasksRes.data.total || 0,
        pendingTasks: tasks.filter(t => t.status === 'pending' || t.status === 'in_progress').length,
        activeWorkflows: workflows.filter(w => w.is_active).length,
        recentChats: 0
      })

      setRecentTasks(tasks.slice(0, 5))
      setActiveWorkflows(workflows.filter(w => w.is_active).slice(0, 5))
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'urgent': return 'text-red-600 bg-red-50'
      case 'high': return 'text-orange-600 bg-orange-50'
      case 'medium': return 'text-yellow-600 bg-yellow-50'
      default: return 'text-gray-600 bg-gray-50'
    }
  }

  if (isLoading) {
    return <div className="text-center py-8">Loading...</div>
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Dashboard</h1>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="card">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
              <CheckSquare className="text-blue-600" size={24} />
            </div>
            <div>
              <p className="text-sm text-gray-500">Total Tasks</p>
              <p className="text-2xl font-bold text-gray-900">{stats.totalTasks}</p>
            </div>
          </div>
          <p className="text-sm text-gray-500 mt-2">{stats.pendingTasks} pending</p>
        </div>

        <div className="card">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
              <Workflow className="text-green-600" size={24} />
            </div>
            <div>
              <p className="text-sm text-gray-500">Active Workflows</p>
              <p className="text-2xl font-bold text-gray-900">{stats.activeWorkflows}</p>
            </div>
          </div>
          <p className="text-sm text-gray-500 mt-2">Automating your work</p>
        </div>

        <div className="card">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center">
              <MessageSquare className="text-purple-600" size={24} />
            </div>
            <div>
              <p className="text-sm text-gray-500">AI Assistant</p>
              <p className="text-2xl font-bold text-gray-900">Ready</p>
            </div>
          </div>
          <p className="text-sm text-gray-500 mt-2">Ask anything</p>
        </div>

        <div className="card">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center">
              <TrendingUp className="text-orange-600" size={24} />
            </div>
            <div>
              <p className="text-sm text-gray-500">Productivity</p>
              <p className="text-2xl font-bold text-gray-900">+12%</p>
            </div>
          </div>
          <p className="text-sm text-gray-500 mt-2">This week</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Recent Tasks */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Recent Tasks</h2>
            <Link to="/tasks" className="text-primary-600 hover:underline text-sm flex items-center gap-1">
              View All <ArrowRight size={16} />
            </Link>
          </div>

          {recentTasks.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No tasks yet. Create your first task!</p>
          ) : (
            <div className="space-y-3">
              {recentTasks.map((task) => (
                <div key={task.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{task.title}</p>
                    {task.deadline && (
                      <p className="text-sm text-gray-500 flex items-center gap-1">
                        <Clock size={14} />
                        Due {format(new Date(task.deadline), 'MMM d')}
                      </p>
                    )}
                  </div>
                  <span className={`px-2 py-1 rounded text-xs font-medium ${getPriorityColor(task.priority)}`}>
                    {task.priority}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Active Workflows */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Active Workflows</h2>
            <Link to="/workflows" className="text-primary-600 hover:underline text-sm flex items-center gap-1">
              View All <ArrowRight size={16} />
            </Link>
          </div>

          {activeWorkflows.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No active workflows. Create one to automate your tasks!</p>
          ) : (
            <div className="space-y-3">
              {activeWorkflows.map((workflow) => (
                <div key={workflow.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{workflow.name}</p>
                    <p className="text-sm text-gray-500">{workflow.description || 'No description'}</p>
                  </div>
                  <div className="flex items-center gap-2 text-green-600">
                    <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                    <span className="text-sm font-medium">Active</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card mt-8">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link to="/tasks" className="flex items-center gap-3 p-4 bg-blue-50 rounded-lg hover:bg-blue-100 transition-colors">
            <CheckSquare className="text-blue-600" size={24} />
            <div>
              <p className="font-medium text-gray-900">Create Task</p>
              <p className="text-sm text-gray-500">Add a new task to your list</p>
            </div>
          </Link>

          <Link to="/workflows/new" className="flex items-center gap-3 p-4 bg-green-50 rounded-lg hover:bg-green-100 transition-colors">
            <Workflow className="text-green-600" size={24} />
            <div>
              <p className="font-medium text-gray-900">New Workflow</p>
              <p className="text-sm text-gray-500">Automate a repetitive task</p>
            </div>
          </Link>

          <Link to="/chat" className="flex items-center gap-3 p-4 bg-purple-50 rounded-lg hover:bg-purple-100 transition-colors">
            <MessageSquare className="text-purple-600" size={24} />
            <div>
              <p className="font-medium text-gray-900">Ask AI Assistant</p>
              <p className="text-sm text-gray-500">Get help with planning</p>
            </div>
          </Link>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
