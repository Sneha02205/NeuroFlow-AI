import { useState, useCallback, useEffect } from 'react'
import { useNavigate, useParams, Link } from 'react-router-dom'
import ReactFlow, {
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Handle,
  Position
} from 'react-flow-renderer'
import api from '../services/api'
import { ArrowLeft, Save, Play, Zap, MessageSquare, Send, Clock, GitBranch } from 'lucide-react'
import 'react-flow-renderer/dist/style.css'

// Custom Node Components
function TriggerNode({ data }) {
  return (
    <div className="bg-green-100 border-2 border-green-500 rounded-lg p-3 w-48">
      <div className="flex items-center gap-2 mb-1">
        <Zap size={16} className="text-green-600" />
        <span className="font-semibold text-green-800 text-sm">Trigger</span>
      </div>
      <p className="text-xs text-green-700">{data.label}</p>
      <Handle type="source" position={Position.Bottom} className="w-2 h-2" />
    </div>
  )
}

function AIAgentNode({ data }) {
  return (
    <div className="bg-purple-100 border-2 border-purple-500 rounded-lg p-3 w-48">
      <Handle type="target" position={Position.Top} className="w-2 h-2" />
      <div className="flex items-center gap-2 mb-1">
        <MessageSquare size={16} className="text-purple-600" />
        <span className="font-semibold text-purple-800 text-sm">AI Agent</span>
      </div>
      <p className="text-xs text-purple-700">{data.label}</p>
      <Handle type="source" position={Position.Bottom} className="w-2 h-2" />
    </div>
  )
}

function ActionNode({ data }) {
  return (
    <div className="bg-blue-100 border-2 border-blue-500 rounded-lg p-3 w-48">
      <Handle type="target" position={Position.Top} className="w-2 h-2" />
      <div className="flex items-center gap-2 mb-1">
        <Send size={16} className="text-blue-600" />
        <span className="font-semibold text-blue-800 text-sm">Action</span>
      </div>
      <p className="text-xs text-blue-700">{data.label}</p>
      <Handle type="source" position={Position.Bottom} className="w-2 h-2" />
    </div>
  )
}

function ConditionNode({ data }) {
  return (
    <div className="bg-yellow-100 border-2 border-yellow-500 rounded-lg p-3 w-48">
      <Handle type="target" position={Position.Top} className="w-2 h-2" />
      <div className="flex items-center gap-2 mb-1">
        <GitBranch size={16} className="text-yellow-600" />
        <span className="font-semibold text-yellow-800 text-sm">Condition</span>
      </div>
      <p className="text-xs text-yellow-700">{data.label}</p>
      <Handle type="source" position={Position.Bottom} className="w-2 h-2" />
    </div>
  )
}

function DelayNode({ data }) {
  return (
    <div className="bg-orange-100 border-2 border-orange-500 rounded-lg p-3 w-48">
      <Handle type="target" position={Position.Top} className="w-2 h-2" />
      <div className="flex items-center gap-2 mb-1">
        <Clock size={16} className="text-orange-600" />
        <span className="font-semibold text-orange-800 text-sm">Delay</span>
      </div>
      <p className="text-xs text-orange-700">{data.label}</p>
      <Handle type="source" position={Position.Bottom} className="w-2 h-2" />
    </div>
  )
}

const nodeTypes = {
  trigger: TriggerNode,
  ai_agent: AIAgentNode,
  action: ActionNode,
  condition: ConditionNode,
  delay: DelayNode
}

function WorkflowBuilder() {
  const navigate = useNavigate()
  const { id } = useParams()
  const isEditing = Boolean(id)

  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])
  const [workflowName, setWorkflowName] = useState('')
  const [workflowDescription, setWorkflowDescription] = useState('')
  const [triggerType, setTriggerType] = useState('manual')
  const [isActive, setIsActive] = useState(false)
  const [selectedNode, setSelectedNode] = useState(null)
  const [isSaving, setIsSaving] = useState(false)
  const [isLoading, setIsLoading] = useState(isEditing)

  useEffect(() => {
    if (isEditing) {
      fetchWorkflow()
    }
  }, [id])

  const fetchWorkflow = async () => {
    try {
      const response = await api.get(`/api/v1/workflows/${id}`)
      const workflow = response.data
      
      setWorkflowName(workflow.name)
      setWorkflowDescription(workflow.description || '')
      setTriggerType(workflow.trigger_type || 'manual')
      setIsActive(workflow.is_active)
      
      // Convert nodes to ReactFlow format
      const flowNodes = (workflow.nodes || []).map((node, index) => ({
        id: node.id,
        type: node.type,
        position: node.position || { x: 100, y: 100 + index * 100 },
        data: node.data
      }))
      
      const flowEdges = (workflow.edges || []).map(edge => ({
        id: edge.id,
        source: edge.source,
        target: edge.target,
        sourceHandle: edge.sourceHandle,
        targetHandle: edge.targetHandle
      }))
      
      setNodes(flowNodes)
      setEdges(flowEdges)
    } catch (error) {
      console.error('Failed to fetch workflow:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const onConnect = useCallback(
    (params) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  )

  const addNode = (type) => {
    const newNode = {
      id: `node-${Date.now()}`,
      type,
      position: { x: 100 + Math.random() * 200, y: 100 + Math.random() * 200 },
      data: { label: getDefaultLabel(type) }
    }
    setNodes((nds) => [...nds, newNode])
  }

  const getDefaultLabel = (type) => {
    switch (type) {
      case 'trigger': return 'Start Trigger'
      case 'ai_agent': return 'AI Processing'
      case 'action': return 'Send Notification'
      case 'condition': return 'Check Condition'
      case 'delay': return 'Wait 5 minutes'
      default: return 'New Node'
    }
  }

  const updateNodeData = (nodeId, newData) => {
    setNodes((nds) =>
      nds.map((node) =>
        node.id === nodeId
          ? { ...node, data: { ...node.data, ...newData } }
          : node
      )
    )
  }

  const deleteNode = (nodeId) => {
    setNodes((nds) => nds.filter((node) => node.id !== nodeId))
    setEdges((eds) => eds.filter((edge) => edge.source !== nodeId && edge.target !== nodeId))
    setSelectedNode(null)
  }

  const handleSave = async () => {
    if (!workflowName.trim()) {
      alert('Please enter a workflow name')
      return
    }

    setIsSaving(true)

    try {
      const workflowData = {
        name: workflowName,
        description: workflowDescription,
        trigger_type: triggerType,
        is_active: isActive,
        nodes: nodes.map(n => ({ id: n.id, type: n.type, position: n.position, data: n.data })),
        edges: edges.map(e => ({ id: e.id, source: e.source, target: e.target }))
      }

      if (isEditing) {
        await api.put(`/api/v1/workflows/${id}`, workflowData)
      } else {
        await api.post('/api/v1/workflows', workflowData)
      }

      navigate('/workflows')
    } catch (error) {
      console.error('Failed to save workflow:', error)
      alert('Failed to save workflow')
    } finally {
      setIsSaving(false)
    }
  }

  const handleExecute = async () => {
    if (!isEditing) {
      alert('Please save the workflow first')
      return
    }

    try {
      await api.post(`/api/v1/workflows/${id}/execute`, {})
      alert('Workflow executed!')
    } catch (error) {
      console.error('Failed to execute workflow:', error)
      alert('Failed to execute workflow')
    }
  }

  if (isLoading) {
    return <div className="text-center py-8">Loading workflow...</div>
  }

  return (
    <div className="h-screen flex flex-col -m-8">
      {/* Header */}
      <div className="bg-white border-b px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link to="/workflows" className="text-gray-500 hover:text-gray-700">
            <ArrowLeft size={24} />
          </Link>
          <div>
            <input
              type="text"
              value={workflowName}
              onChange={(e) => setWorkflowName(e.target.value)}
              placeholder="Workflow Name"
              className="text-xl font-bold bg-transparent border-none outline-none placeholder-gray-400"
            />
            <input
              type="text"
              value={workflowDescription}
              onChange={(e) => setWorkflowDescription(e.target.value)}
              placeholder="Description (optional)"
              className="text-sm text-gray-500 bg-transparent border-none outline-none block w-full placeholder-gray-400"
            />
          </div>
        </div>

        <div className="flex items-center gap-3">
          <select
            value={triggerType}
            onChange={(e) => setTriggerType(e.target.value)}
            className="px-3 py-2 border rounded-lg text-sm"
          >
            <option value="manual">Manual Trigger</option>
            <option value="schedule">Schedule</option>
            <option value="event">Event</option>
            <option value="webhook">Webhook</option>
          </select>

          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={isActive}
              onChange={(e) => setIsActive(e.target.checked)}
              className="rounded"
            />
            Active
          </label>

          {isEditing && (
            <button
              onClick={handleExecute}
              className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
            >
              <Play size={18} />
              Run
            </button>
          )}

          <button
            onClick={handleSave}
            disabled={isSaving}
            className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
          >
            <Save size={18} />
            {isSaving ? 'Saving...' : 'Save'}
          </button>
        </div>
      </div>

      <div className="flex-1 flex">
        {/* Sidebar */}
        <div className="w-64 bg-white border-r p-4">
          <h3 className="font-semibold text-gray-900 mb-4">Add Nodes</h3>
          
          <div className="space-y-2">
            <button
              onClick={() => addNode('trigger')}
              className="w-full flex items-center gap-3 p-3 bg-green-50 hover:bg-green-100 rounded-lg transition-colors text-left"
            >
              <Zap size={20} className="text-green-600" />
              <div>
                <p className="font-medium text-green-900">Trigger</p>
                <p className="text-xs text-green-700">Start the workflow</p>
              </div>
            </button>

            <button
              onClick={() => addNode('ai_agent')}
              className="w-full flex items-center gap-3 p-3 bg-purple-50 hover:bg-purple-100 rounded-lg transition-colors text-left"
            >
              <MessageSquare size={20} className="text-purple-600" />
              <div>
                <p className="font-medium text-purple-900">AI Agent</p>
                <p className="text-xs text-purple-700">Process with AI</p>
              </div>
            </button>

            <button
              onClick={() => addNode('action')}
              className="w-full flex items-center gap-3 p-3 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors text-left"
            >
              <Send size={20} className="text-blue-600" />
              <div>
                <p className="font-medium text-blue-900">Action</p>
                <p className="text-xs text-blue-700">Perform an action</p>
              </div>
            </button>

            <button
              onClick={() => addNode('condition')}
              className="w-full flex items-center gap-3 p-3 bg-yellow-50 hover:bg-yellow-100 rounded-lg transition-colors text-left"
            >
              <GitBranch size={20} className="text-yellow-600" />
              <div>
                <p className="font-medium text-yellow-900">Condition</p>
                <p className="text-xs text-yellow-700">Branch based on condition</p>
              </div>
            </button>

            <button
              onClick={() => addNode('delay')}
              className="w-full flex items-center gap-3 p-3 bg-orange-50 hover:bg-orange-100 rounded-lg transition-colors text-left"
            >
              <Clock size={20} className="text-orange-600" />
              <div>
                <p className="font-medium text-orange-900">Delay</p>
                <p className="text-xs text-orange-700">Wait for a duration</p>
              </div>
            </button>
          </div>

          {/* Node Configuration */}
          {selectedNode && (
            <div className="mt-6 pt-6 border-t">
              <h3 className="font-semibold text-gray-900 mb-4">Configure Node</h3>
              <div className="space-y-3">
                <div>
                  <label className="text-sm text-gray-600">Label</label>
                  <input
                    type="text"
                    value={selectedNode.data?.label || ''}
                    onChange={(e) => updateNodeData(selectedNode.id, { label: e.target.value })}
                    className="w-full px-3 py-2 border rounded-lg text-sm mt-1"
                  />
                </div>
                
                {selectedNode.type === 'ai_agent' && (
                  <div>
                    <label className="text-sm text-gray-600">Prompt</label>
                    <textarea
                      value={selectedNode.data?.prompt || ''}
                      onChange={(e) => updateNodeData(selectedNode.id, { prompt: e.target.value })}
                      className="w-full px-3 py-2 border rounded-lg text-sm mt-1 resize-none"
                      rows={3}
                      placeholder="Enter AI prompt..."
                    />
                  </div>
                )}

                {selectedNode.type === 'action' && (
                  <div>
                    <label className="text-sm text-gray-600">Action Type</label>
                    <select
                      value={selectedNode.data?.actionType || 'notification'}
                      onChange={(e) => updateNodeData(selectedNode.id, { actionType: e.target.value })}
                      className="w-full px-3 py-2 border rounded-lg text-sm mt-1"
                    >
                      <option value="notification">Send Notification</option>
                      <option value="email">Send Email</option>
                      <option value="create_task">Create Task</option>
                    </select>
                  </div>
                )}

                <button
                  onClick={() => deleteNode(selectedNode.id)}
                  className="w-full px-4 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 transition-colors text-sm"
                >
                  Delete Node
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Flow Canvas */}
        <div className="flex-1">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={(_, node) => setSelectedNode(node)}
            onPaneClick={() => setSelectedNode(null)}
            nodeTypes={nodeTypes}
            fitView
          >
            <Background />
            <Controls />
          </ReactFlow>
        </div>
      </div>
    </div>
  )
}

export default WorkflowBuilder
