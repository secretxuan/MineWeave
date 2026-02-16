import { create } from 'zustand'
import { Node, Edge } from 'reactflow'

interface WorkflowState {
  id: string | null
  name: string
  description: string
  nodes: Node[]
  edges: Edge[]
  variables: Record<string, any>
  selectedNode: Node | null
  isRunning: boolean
  executionLog: any[]

  setId: (id: string | null) => void
  setName: (name: string) => void
  setDescription: (description: string) => void
  setNodes: (nodes: Node[]) => void
  setEdges: (edges: Edge[]) => void
  addNode: (node: Node) => void
  updateNode: (nodeId: string, data: any) => void
  deleteNode: (nodeId: string) => void
  setSelectedNode: (node: Node | null) => void
  setIsRunning: (running: boolean) => void
  setExecutionLog: (log: any[]) => void
  reset: () => void
}

export const useWorkflowStore = create<WorkflowState>((set) => ({
  id: null,
  name: '未命名工作流',
  description: '',
  nodes: [],
  edges: [],
  variables: {},
  selectedNode: null,
  isRunning: false,
  executionLog: [],

  setId: (id) => set({ id }),
  setName: (name) => set({ name }),
  setDescription: (description) => set({ description }),
  setNodes: (nodes) => set({ nodes }),
  setEdges: (edges) => set({ edges }),
  addNode: (node) => set((state) => ({ nodes: [...state.nodes, node] })),
  updateNode: (nodeId, data) =>
    set((state) => ({
      nodes: state.nodes.map((node) =>
        node.id === nodeId ? { ...node, data: { ...node.data, ...data } } : node
      ),
    })),
  deleteNode: (nodeId) =>
    set((state) => ({
      nodes: state.nodes.filter((node) => node.id !== nodeId),
      edges: state.edges.filter(
        (edge) => edge.source !== nodeId && edge.target !== nodeId
      ),
    })),
  setSelectedNode: (node) => set({ selectedNode: node }),
  setIsRunning: (running) => set({ isRunning: running }),
  setExecutionLog: (log) => set({ executionLog: log }),
  reset: () =>
    set({
      id: null,
      name: '未命名工作流',
      description: '',
      nodes: [],
      edges: [],
      variables: {},
      selectedNode: null,
      isRunning: false,
      executionLog: [],
    }),
}))
