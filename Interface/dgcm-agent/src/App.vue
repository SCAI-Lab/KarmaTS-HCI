<template>
  <div id="app">
    <!-- Top Bar -->
    <div class="topbar">LOGO PLACEHOLDER</div>

    <div class="layout">
      <!-- Left: Filters -->
      <div class="left">
        <div class="section-title">filter</div>
        <el-card shadow="never" class="filter-card">
          <el-radio-group v-model="filterMode" size="small" class="block">
            <el-radio-button label="lag">lag</el-radio-button>
            <el-radio-button label="expert">expert</el-radio-button>
            <el-radio-button label="confidence">confidence</el-radio-button>
          </el-radio-group>

          <div v-if="filterMode==='lag'" class="lag-controls">
            <div class="lag-row">
              <el-input-number v-model="lagRange[0]" :min="minLag" :max="lagRange[1]" :step="1" size="small" />
              <span class="to-label">to</span>
              <el-input-number v-model="lagRange[1]" :min="lagRange[0]" :max="maxLag" :step="1" size="small" />
            </div>
            <div class="lag-slider-wrap">
              <el-slider v-model="lagRange" range :min="minLag" :max="maxLag" @change="applyLagFilter" />
            </div>
          </div>

          <div v-else-if="filterMode==='expert'" class="todo-block">
            <el-alert title="Expert filter TODO" type="info" :closable="false" />
          </div>

          <div v-else class="todo-block">
            <el-alert title="Confidence filter TODO" type="info" :closable="false" />
          </div>
        </el-card>
      </div>

      <!-- Center: Graph View -->
      <div class="center">
        <!-- row 1: graph view -->
        <div class="main-top-row">
          <div ref="graphContainer" class="graph-container"></div>
          <div class="toolbar">
            <el-switch v-model="editMode" active-text="Editing" inactive-text="View" />
            <el-button type="primary" :disabled="!hasUnsavedChanges" @click="alertTodo('Save changes API / Export')">Save</el-button>
            <span class="status">{{ statusText }}</span>
          </div>
        </div>
        <!-- row 2: middle band (toolbar left, controls right) -->
        <div class="middle-band">
          <div class="bottom-row">
            <div class="actions">
              <span class="group-label">Graph</span>
              <el-button @click="openLoadDialog" title="Load existing graph">Load Graph</el-button>
              <el-button @click="alertTodo('Create new graph flow (/api/new)')" title="Create a new graph">New Graph</el-button>
              <el-divider direction="vertical" class="thin-divider" />
              <span class="group-label">Simulation</span>
              <span class="field-label">Length</span>
              <el-input-number v-model="simLength" :min="0" :step="50" size="small" aria-label="Simulation length" />
              <el-button @click="simulate" type="primary" title="Run simulation">Run</el-button>
            </div>
          </div>
        </div>
        <!-- row 3: simulation view -->
        <div class="sim-view">
          <div ref="plotContainer" class="plot-container"></div>
        </div>
      </div>

      <!-- Right: Node/Edge Edit Panel -->
      <div class="right">
        <div class="section-title">node/edge edit</div>
        <el-card shadow="never" class="editor-card">
          <div v-if="selected.type==='node'">
            <div class="selected-header">
              <div>Selected Node: <b>{{ selected.id }}</b></div>
            </div>
            <NodeEditor 
              ref="nodeEditor"
              @save-node="handleSaveNode"
              @cancel-node="handleCancelNode"
            />
          </div>
          <div v-else-if="selected.type==='edge'">
            <div class="selected-header">
              <div>Selected Edge: <b>{{ getEdgeLabel(selected.id) }}</b></div>
            </div>
            <EdgeEditor 
              ref="edgeEditor"
              @save-edge="handleSaveEdge"
              @cancel-edge="handleCancelEdge"
            />
          </div>
          <div v-else class="todo-block">
            <el-empty description="Select a node or edge to edit" />
          </div>
        </el-card>
      </div>
      
    </div>

    

    <!-- Load Dialog -->
    <el-dialog title="Load Graph" v-model="loadDialogVisible" width="40%">
      <el-tabs v-model="loadTab">
        <el-tab-pane label="Select Existing" name="existing">
          <el-select v-model="selectedGraph" placeholder="Select graph" style="width:100%; margin-top: 16px;">
            <el-option v-for="g in availableGraphs" :key="g" :label="g" :value="g" />
          </el-select>
          <div style="margin-top: 16px; text-align: right;">
            <el-button type="primary" :disabled="!selectedGraph" @click="loadSelected">Load Selected</el-button>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="Upload New" name="upload">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            drag
            action=""
            :http-request="handleUpload"
            accept=".zip"
            :limit="1"
            :on-exceed="handleExceed"
            style="margin-top: 16px;">
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              Drop your graph zip file here or <em>click to browse</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                Zip file containing graph_info.json and related files
              </div>
            </template>
          </el-upload>
          <div style="margin-top: 16px; text-align: right;">
            <el-button type="primary" @click="submitUpload">Upload and Load</el-button>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
  </div>
  
</template>

<script>
import { Network, DataSet, DataView } from 'vis-network/standalone/umd/vis-network'
import Plotly from 'plotly.js/dist/plotly'
import apiClient from '@/axiosConfig.js'
import NodeEditor from '@/containers/NodeEditor.vue'
import EdgeEditor from '@/containers/EdgeEditor.vue'

export default {
  name: 'App',
  components: {
    NodeEditor,
    EdgeEditor
  },
  data() {
    return {
      // graph
      network: null,
      nodesDS: null,
      edgesDS: null,
      edgesView: null,
      lags: [],
      lagRange: [0, 0],
      minLag: 0,
      maxLag: 0,
      filterMode: 'lag',

      // selection
      selected: { type: null, id: null },

      // toolbar
      editMode: true,
      hasUnsavedChanges: false,
      statusText: '',

      // load dialog
      loadDialogVisible: false,
      loadTab: 'existing',
      availableGraphs: [],
      selectedGraph: '',

      // simulate
      simLength: 0,
    }
  },
  methods: {
    alertTodo(msg) {
      this.$alert(msg + ' — TODO', 'Not implemented', { confirmButtonText: 'OK' })
    },

    openLoadDialog() {
      this.loadDialogVisible = true
      apiClient.post('/all_graphs').then(res => {
        console.log('Available graphs response:', res.data)
        this.availableGraphs = res.data || []
        console.log('Set availableGraphs to:', this.availableGraphs)
      }).catch(err => {
        console.error('Error fetching graphs:', err)
        this.availableGraphs = []
      })
    },

    loadSelected() {
      apiClient.post('/load_graph', { graph_name: this.selectedGraph }).then(res => {
        const pkg = res.data
        // build datasets
        this.nodesDS = new DataSet(pkg.graph.nodes)
        this.edgesDS = new DataSet(pkg.graph.edges)
        this.lags = pkg.lags || []
        if (this.lags.length > 0) {
          this.minLag = Math.min(...this.lags)
          this.maxLag = Math.max(...this.lags)
          this.lagRange = [this.minLag, this.maxLag]
        } else {
          this.minLag = 0; this.maxLag = 0; this.lagRange = [0, 0]
        }

        this.editMode = false  // Set to view mode after loading
        this.renderNetwork()
        this.loadDialogVisible = false
        this.statusText = `Loaded graph: ${this.selectedGraph}`
      })
    },

    handleUpload(options) {
      const formData = new FormData()
      formData.append('file', options.file)
      
      return apiClient.post('/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      }).then(res => {
        this.$message.success('Graph uploaded successfully')
        // Automatically load the newly uploaded graph
        this.selectedGraph = res.data.graph_name
        this.availableGraphs.push(res.data.graph_name)
        this.loadSelected()
      }).catch(() => {
        this.$message.error('Failed to upload graph')
      })
    },

    submitUpload() {
      this.$refs.uploadRef.submit()
    },

    handleExceed() {
      this.$message.warning('Only one file can be uploaded at a time')
    },

    renderNetwork() {
      const container = this.$refs.graphContainer
      const options = {
        manipulation: { enabled: this.editMode },
        interaction: { hover: true }
      }
      const filter = (edge) => edge.lag >= this.lagRange[0] && edge.lag <= this.lagRange[1]
      this.edgesView = new DataView(this.edgesDS, { filter })
      if (!this.network) {
        this.network = new Network(container, { nodes: this.nodesDS, edges: this.edgesView }, options)
        
        // Use the select event to properly determine what was selected
        this.network.on('select', params => {
          // Check if a node was selected (nodes array has items and edges array is empty or we prioritize nodes)
          if (params.nodes.length > 0) {
            this.handleNodeSelection(params.nodes[0])
          } 
          // Check if an edge was selected (only when no nodes are selected)
          else if (params.edges.length > 0) {
            this.handleEdgeSelection(params.edges[0])
          }
          // Nothing selected
          else {
            this.selected = { type: null, id: null }
          }
        })
      } else {
        this.network.setData({ nodes: this.nodesDS, edges: this.edgesView })
        this.network.setOptions(options)
      }
    },

    handleNodeSelection(nodeId) {
      if (!nodeId) return
      this.selected = { type: 'node', id: nodeId }
      this.$nextTick(() => {
        const nodeData = this.nodesDS.get(nodeId)
        if (this.$refs.nodeEditor) {
          this.$refs.nodeEditor.setData(nodeData)
          this.$refs.nodeEditor.setEditMode('edit')
        }
      })
    },

    handleEdgeSelection(edgeId) {
      if (!edgeId) return
      this.selected = { type: 'edge', id: edgeId }
      this.$nextTick(() => {
        const edgeData = this.edgesDS.get(edgeId)
        if (edgeData && this.$refs.edgeEditor) {
          const fromNode = this.nodesDS.get(edgeData.from)
          const toNode = this.nodesDS.get(edgeData.to)
          this.$refs.edgeEditor.setData(fromNode.type, toNode.type, edgeData)
          this.$refs.edgeEditor.setEditMode('edit')
        }
      })
    },

    getEdgeLabel(edgeId) {
      if (!edgeId || !this.edgesDS) return ''
      const edge = this.edgesDS.get(edgeId)
      return edge ? `${edge.from} → ${edge.to}` : ''
    },

    handleSaveNode(payload) {
      const { edit_type, data } = payload
      if (edit_type === 'edit') {
        // Update existing node
        const nodeId = data.nodeName
        const updateData = {
          id: nodeId,
          label: nodeId,
          ...data.attr
        }
        this.nodesDS.update(updateData)
        this.$message.success(`Node "${nodeId}" updated successfully`)
        this.hasUnsavedChanges = true
        this.statusText = 'Unsaved changes'
      }
      // Clear selection after save
      this.network.unselectAll()
      this.selected = { type: null, id: null }
    },

    handleCancelNode() {
      this.network.unselectAll()
      this.selected = { type: null, id: null }
    },

    handleSaveEdge(payload) {
      const { edit_type, data } = payload
      if (edit_type === 'edit') {
        // Update existing edge
        const edgeId = this.selected.id
        const updateData = {
          id: edgeId,
          from: data.from,
          to: data.to,
          lag: data.lag,
          ...data.attr
        }
        this.edgesDS.update(updateData)
        this.$message.success(`Edge "${data.from} → ${data.to}" updated successfully`)
        this.hasUnsavedChanges = true
        this.statusText = 'Unsaved changes'
      }
      // Clear selection after save
      this.network.unselectAll()
      this.selected = { type: null, id: null }
    },

    handleCancelEdge() {
      this.network.unselectAll()
      this.selected = { type: null, id: null }
    },

    applyLagFilter() {
      if (this.edgesView) this.edgesView.refresh()
    },

    simulate() {
      if (!this.selectedGraph) {
        this.alertTodo('Load a graph first')
        return
      }
      apiClient.post('/plotly', { len: Math.floor(this.simLength) })
        .then(res => {
          const data = res.data
          Plotly.newPlot(this.$refs.plotContainer, data.data, data.layout, { responsive: true })
        })
        .catch(() => {
          this.alertTodo('Simulation failed or backend not running')
        })
    },
  },
  watch: {
    editMode(val) {
      if (this.network) this.network.setOptions({ manipulation: { enabled: val } })
    }
  }
}
</script>

<style scoped>
#app {
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
  min-height: 100vh;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.topbar {
  height: 56px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  padding: 0 24px;
  margin-bottom: 20px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  color: white;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.layout { 
  display: grid; 
  grid-template-columns: 280px 1fr 320px; 
  gap: 20px; 
}

.left, .center, .right { 
  min-height: 480px;
}

.center { 
  display: flex; 
  flex-direction: column; 
  gap: 16px;
}

.main-top-row { 
  display: flex; 
  flex-direction: column; 
  width: 100%; 
  background: white;
  border: none;
  border-radius: 12px; 
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: box-shadow 0.3s ease;
}

.main-top-row:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}

.middle-band { 
  display: flex; 
  justify-content: flex-end; 
  align-items: center; 
  gap: 16px; 
  width: 100%; 
}

.section-title { 
  font-weight: 700; 
  margin-bottom: 12px; 
  color: #2d3748;
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.filter-card, .editor-card { 
  min-height: 420px;
  background: white;
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: box-shadow 0.3s ease;
}

.filter-card:hover, .editor-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}

.graph-container { 
  height: 520px;
  background: #f8f9fa;
  border-radius: 8px;
}

.toolbar { 
  display: flex; 
  align-items: center; 
  gap: 12px; 
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 10px; 
  padding: 10px 16px; 
  margin: 16px 0 0 0; 
  align-self: flex-start;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
}

.status { 
  margin-left: auto; 
  color: #718096;
  font-size: 13px;
  font-weight: 500;
}

.bottom-row { 
  display: flex; 
  align-items: center; 
  gap: 12px; 
}

.actions { 
  display: flex; 
  align-items: center; 
  gap: 10px; 
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 10px; 
  padding: 10px 16px;
  align-self: start;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
}

.group-label { 
  font-weight: 700; 
  margin-right: 8px;
  color: #4a5568;
  font-size: 13px;
}

.field-label { 
  margin-left: 10px; 
  margin-right: 6px; 
  color: #718096;
  font-size: 12px;
  font-weight: 500;
}

.thin-divider { 
  margin: 0 10px;
  height: 24px;
}

.sim-view { 
  width: 100%;
  margin-top: 4px;
}

.plot-container { 
  background: white;
  border: none;
  border-radius: 12px; 
  height: 360px; 
  width: 100%;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  padding: 12px;
}

.lag-row { 
  display: flex; 
  align-items: center; 
  gap: 10px; 
  margin: 12px 0; 
}

.to-label { 
  color: #718096;
  font-size: 13px;
  font-weight: 500;
}

.todo-block { 
  margin-top: 12px;
  padding: 12px;
  background: #f7fafc;
  border-radius: 8px;
}

.lag-controls { 
  padding: 12px 16px;
}

.lag-slider-wrap { 
  padding: 8px 16px;
  margin-top: 8px;
}

.selected-header {
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e2e8f0;
  font-size: 14px;
  color: #2d3748;
}
</style>