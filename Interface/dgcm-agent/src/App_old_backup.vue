<template>
  <div id="app">
    <!-- Dashboard Header -->
    <div class="dashboard-header">
      <div class="header-left">
        <div class="logo-container">
          <el-icon class="logo-icon"><Histogram /></el-icon>
          <span class="logo-text">GraphicalTS</span>
        </div>
        <el-divider direction="vertical" class="header-divider" />
        <span class="header-subtitle">Dynamic Causal Graph Modeling</span>
      </div>
      <div class="header-right">
        <el-badge :value="hasUnsavedChanges ? '!' : ''" class="item" :hidden="!hasUnsavedChanges">
          <el-button :icon="Document" circle />
        </el-badge>
        <el-dropdown>
          <el-avatar :size="36" style="background-color: #667eea; cursor: pointer;">
            <el-icon><User /></el-icon>
          </el-avatar>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item :icon="Setting">Settings</el-dropdown-item>
              <el-dropdown-item :icon="QuestionFilled">Help</el-dropdown-item>
              <el-dropdown-item divided>Sign Out</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <div class="dashboard-container">
      <!-- Sidebar Navigation -->
      <div class="sidebar" :class="{ collapsed: sidebarCollapsed }">
        <el-button 
          class="collapse-btn" 
          :icon="sidebarCollapsed ? Expand : Fold" 
          circle 
          @click="toggleSidebar"
        />
        
        <div class="sidebar-menu">
          <div 
            class="menu-item" 
            :class="{ active: activeView === 'graph' }"
            @click="activeView = 'graph'"
          >
            <el-icon class="menu-icon"><Share /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Graph Editor</span>
          </div>
          
          <div 
            class="menu-item"
            :class="{ active: activeView === 'simulation' }"
            @click="activeView = 'simulation'"
          >
            <el-icon class="menu-icon"><TrendCharts /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Simulation</span>
          </div>
          
          <div 
            class="menu-item"
            :class="{ active: activeView === 'filter' }"
            @click="activeView = 'filter'"
          >
            <el-icon class="menu-icon"><Filter /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Filters</span>
          </div>

          <div 
            class="menu-item"
            :class="{ active: activeView === 'comparison' }"
            @click="activeView = 'comparison'"
          >
            <el-icon class="menu-icon"><Rank /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Comparison</span>
          </div>

          <div 
            class="menu-item"
            :class="{ active: activeView === 'overview' }"
            @click="activeView = 'overview'"
          >
            <el-icon class="menu-icon"><DataAnalysis /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Overview</span>
          </div>
        </div>
      </div>

      <!-- Main Content Area: 2-column layout -->
      <div class="main-content">
        <!-- CENTER: Graph Visualization (Always Visible) -->
        <div class="graph-section">
          <div class="section-header">
            <div class="header-left-section">
              <h2 class="section-title">
                <el-icon><Share /></el-icon>
                Network Graph
              </h2>
              <el-tag v-if="selectedGraph" type="info" size="small">{{ selectedGraph }}</el-tag>
            </div>
            <div class="header-actions">
              <el-switch v-model="editMode" active-text="Edit" inactive-text="View" size="small" />
              <el-button @click="openLoadDialog" size="small" :icon="FolderOpened">Load</el-button>
              <el-button @click="alertTodo('Create new graph')" size="small" :icon="Plus">New</el-button>
              <el-button type="primary" size="small" :disabled="!hasUnsavedChanges" @click="alertTodo('Save changes API / Export')">
                <el-icon><Upload /></el-icon>
                Save
              </el-button>
            </div>
          </div>
          
          <div class="graph-wrapper">
            <div ref="graphContainer" class="graph-container"></div>
          </div>
        </div>

        <!-- Simulation View -->
        <div v-show="activeView === 'simulation'" class="view-container">
          <div class="view-header">
            <h2 class="view-title">
              <el-icon><TrendCharts /></el-icon>
              Simulation & Analysis
            </h2>
            <div class="view-actions">
              <span class="field-label">Simulation Length:</span>
              <el-input-number v-model="simLength" :min="0" :step="50" size="default" />
              <el-button type="primary" @click="simulate" :icon="VideoPlay">Run Simulation</el-button>
            </div>
          </div>

          <el-card class="dashboard-card full-width" shadow="hover">
            <template #header>
              <div class="card-header">
                <span class="card-title">Time Series Results</span>
                <el-button size="small" :icon="Download">Export Data</el-button>
              </div>
            </template>
            <div ref="plotContainer" class="plot-container"></div>
          </el-card>
        </div>

        <!-- Filter View -->
        <div v-show="activeView === 'filter'" class="view-container">
          <div class="view-header">
            <h2 class="view-title">
              <el-icon><Filter /></el-icon>
              Graph Filters
            </h2>
          </div>

          <div class="filter-grid">
            <el-card class="dashboard-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span class="card-title">Filter Type</span>
                </div>
              </template>
              <el-radio-group v-model="filterMode" size="large" class="filter-mode-group">
                <el-radio-button label="lag">
                  <el-icon><Timer /></el-icon>
                  Lag Filter
                </el-radio-button>
                <el-radio-button label="expert">
                  <el-icon><User /></el-icon>
                  Expert Filter
                </el-radio-button>
                <el-radio-button label="confidence">
                  <el-icon><Star /></el-icon>
                  Confidence Filter
                </el-radio-button>
              </el-radio-group>
            </el-card>

            <el-card class="dashboard-card" shadow="hover" v-if="filterMode==='lag'">
              <template #header>
                <div class="card-header">
                  <span class="card-title">Lag Range Configuration</span>
                </div>
              </template>
              <div class="lag-controls">
                <div class="lag-row">
                  <el-input-number v-model="lagRange[0]" :min="minLag" :max="lagRange[1]" :step="1" size="large" />
                  <span class="to-label">to</span>
                  <el-input-number v-model="lagRange[1]" :min="lagRange[0]" :max="maxLag" :step="1" size="large" />
                </div>
                <div class="lag-slider-wrap">
                  <el-slider v-model="lagRange" range :min="minLag" :max="maxLag" @change="applyLagFilter" />
                </div>
              </div>
            </el-card>

            <el-card class="dashboard-card" shadow="hover" v-else>
              <template #header>
                <div class="card-header">
                  <span class="card-title">{{ filterMode === 'expert' ? 'Expert' : 'Confidence' }} Filter Settings</span>
                </div>
              </template>
              <el-alert 
                :title="`${filterMode === 'expert' ? 'Expert' : 'Confidence'} filter configuration coming soon`" 
                type="info" 
                :closable="false" 
              />
            </el-card>
          </div>
        </div>

        <!-- Algorithm Comparison View -->
        <div v-show="activeView === 'comparison'" class="view-container">
          <div class="view-header">
            <h2 class="view-title">
              <el-icon><Rank /></el-icon>
              Algorithm Comparison
            </h2>
            <div class="view-actions">
              <el-button :icon="RefreshRight" @click="refreshComparison">Refresh</el-button>
            </div>
          </div>

          <AlgorithmComparison 
            :expert-edges="edgesDS ? edgesDS.get() : []"
            @accept-edge="handleAcceptEdge"
            @update-edge-lag="handleUpdateEdgeLag"
          />
        </div>

        <!-- Overview/Stats View -->
        <div v-show="activeView === 'overview'" class="view-container">
          <div class="view-header">
            <h2 class="view-title">
              <el-icon><DataAnalysis /></el-icon>
              Graph Overview
            </h2>
          </div>

          <div class="stats-grid">
            <el-card class="stat-card" shadow="hover">
              <div class="stat-content">
                <div class="stat-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                  <el-icon><Avatar /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-value">{{ nodesDS ? nodesDS.length : 0 }}</div>
                  <div class="stat-label">Total Nodes</div>
                </div>
              </div>
            </el-card>

            <el-card class="stat-card" shadow="hover">
              <div class="stat-content">
                <div class="stat-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                  <el-icon><Connection /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-value">{{ edgesDS ? edgesDS.length : 0 }}</div>
                  <div class="stat-label">Total Edges</div>
                </div>
              </div>
            </el-card>

            <el-card class="stat-card" shadow="hover">
              <div class="stat-content">
                <div class="stat-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                  <el-icon><Timer /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-value">{{ lags.length }}</div>
                  <div class="stat-label">Lag Variations</div>
                </div>
              </div>
            </el-card>

            <el-card class="stat-card" shadow="hover">
              <div class="stat-content">
                <div class="stat-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
                  <el-icon><Document /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-value">{{ selectedGraph || 'None' }}</div>
                  <div class="stat-label">Current Graph</div>
                </div>
              </div>
            </el-card>
          </div>

          <el-card class="dashboard-card full-width" shadow="hover" style="margin-top: 20px;">
            <template #header>
              <div class="card-header">
                <span class="card-title">Graph Information</span>
              </div>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="Edit Mode">
                <el-tag :type="editMode ? 'success' : 'info'">{{ editMode ? 'Enabled' : 'Disabled' }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="Unsaved Changes">
                <el-tag :type="hasUnsavedChanges ? 'warning' : 'success'">{{ hasUnsavedChanges ? 'Yes' : 'No' }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="Min Lag">{{ minLag }}</el-descriptions-item>
              <el-descriptions-item label="Max Lag">{{ maxLag }}</el-descriptions-item>
              <el-descriptions-item label="Current Filter">{{ filterMode }}</el-descriptions-item>
              <el-descriptions-item label="Simulation Length">{{ simLength }}</el-descriptions-item>
            </el-descriptions>
          </el-card>
        </div>
      </div>
    </div>

    <!-- Load Dialog -->
    <el-dialog title="Load Graph" v-model="loadDialogVisible" width="500px">
      <el-tabs v-model="loadTab">
        <el-tab-pane label="Select Existing" name="existing">
          <el-select v-model="selectedGraph" placeholder="Select graph" style="width:100%; margin-top: 16px;" size="large">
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
import AlgorithmComparison from '@/containers/AlgorithmComparison.vue'

export default {
  name: 'App',
  components: {
    NodeEditor,
    EdgeEditor,
    AlgorithmComparison
  },
  data() {
    return {
      // Dashboard
      sidebarCollapsed: false,
      activeView: 'overview',
      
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
      simLength: 100,
    }
  },
  methods: {
    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
    },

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
        this.$message.success(`Graph "${this.selectedGraph}" loaded successfully`)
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
          this.$message.success('Simulation completed successfully')
        })
        .catch(() => {
          this.alertTodo('Simulation failed or backend not running')
        })
    },

    // Algorithm Comparison handlers
    handleAcceptEdge(edge) {
      if (!this.edgesDS) {
        this.$message.warning('Load a graph first')
        return
      }
      
      // Add the discovered edge to the current graph
      const newEdge = {
        id: `${edge.from}-${edge.to}-${edge.lag}`,
        from: edge.from,
        to: edge.to,
        lag: edge.lag,
        label: `lag ${edge.lag}`,
        arrows: 'to',
        // Copy any additional properties from the discovered edge
        weight: edge.weight,
        confidence: edge.confidence
      }
      
      this.edgesDS.add(newEdge)
      this.hasUnsavedChanges = true
      this.$message.success(`Added edge: ${edge.from} → ${edge.to} (lag ${edge.lag})`)
    },

    handleUpdateEdgeLag(payload) {
      if (!this.edgesDS) {
        this.$message.warning('Load a graph first')
        return
      }
      
      const { from, to, lag, newLag } = payload
      
      // Find the existing edge
      const edgeId = `${from}-${to}-${lag}`
      const existingEdge = this.edgesDS.get(edgeId)
      
      if (existingEdge) {
        // Update the edge with new lag
        this.edgesDS.update({
          id: edgeId,
          lag: newLag,
          label: `lag ${newLag}`
        })
        this.hasUnsavedChanges = true
        this.$message.success(`Updated lag for ${from} → ${to} from ${lag} to ${newLag}`)
      }
    },

    refreshComparison() {
      this.$message.info('Comparison view refreshed')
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
* {
  box-sizing: border-box;
}

#app {
  background: #f0f2f5;
  min-height: 100vh;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  display: flex;
  flex-direction: column;
}

/* Dashboard Header */
.dashboard-header {
  height: 64px;
  background: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 32px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.logo-container {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.logo-container:hover {
  transform: scale(1.05);
}

.logo-icon {
  font-size: 32px;
  color: #667eea;
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header-subtitle {
  color: #718096;
  font-size: 14px;
  font-weight: 500;
}

.header-divider {
  height: 32px;
  margin: 0 !important;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

/* Dashboard Container */
.dashboard-container {
  display: flex;
  flex: 1;
  overflow: hidden;
}

/* Sidebar */
.sidebar {
  width: 260px;
  background: white;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.06);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  padding: 20px 0;
  position: relative;
}

.sidebar.collapsed {
  width: 72px;
}

.collapse-btn {
  position: absolute;
  right: -16px;
  top: 16px;
  z-index: 10;
  background: white;
  border: 2px solid #e2e8f0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.sidebar-menu {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 0 16px;
  margin-top: 20px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #4a5568;
  font-weight: 500;
  font-size: 15px;
}

.menu-item:hover {
  background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
  color: #667eea;
  transform: translateX(4px);
}

.menu-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.menu-icon {
  font-size: 20px;
  flex-shrink: 0;
}

.menu-text {
  white-space: nowrap;
}

/* Main Content */
.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.view-container {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.view-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 20px 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.view-title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 24px;
  font-weight: 700;
  color: #2d3748;
  margin: 0;
}

.view-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

/* Dashboard Grid */
.dashboard-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 24px;
}

.dashboard-card {
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.dashboard-card.full-width {
  grid-column: 1 / -1;
}

.dashboard-card:hover {
  transform: translateY(-2px);
}

.graph-card {
  min-height: 600px;
}

.editor-card {
  max-height: 600px;
  overflow-y: auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  font-weight: 600;
  color: #2d3748;
  font-size: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.card-actions {
  display: flex;
  gap: 8px;
}

.graph-container {
  height: 500px;
  background: #f8f9fa;
  border-radius: 8px;
}

.editor-content {
  padding: 16px 0;
}

.selected-info {
  margin-bottom: 20px;
  display: flex;
  justify-content: center;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

/* Filter Grid */
.filter-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.filter-mode-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
  width: 100%;
}

.filter-mode-group :deep(.el-radio-button) {
  width: 100%;
}

.filter-mode-group :deep(.el-radio-button__inner) {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 16px;
  font-size: 15px;
  border-radius: 8px !important;
}

.lag-controls {
  padding: 20px;
}

.lag-row {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.to-label {
  color: #718096;
  font-weight: 600;
  font-size: 14px;
}

.lag-slider-wrap {
  padding: 8px 16px;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;
  margin-bottom: 24px;
}

.stat-card {
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px) scale(1.02);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px;
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 32px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-details {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #2d3748;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  color: #718096;
  font-weight: 500;
  margin-top: 4px;
}

/* Plot Container */
.plot-container {
  min-height: 400px;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 16px;
}

/* Field Label */
.field-label {
  color: #4a5568;
  font-size: 14px;
  font-weight: 600;
}

/* Responsive Design */
@media (max-width: 1400px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .sidebar {
    width: 72px;
  }
  
  .sidebar.collapsed {
    width: 0;
  }
  
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
  
  .filter-grid {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .view-header {
    flex-direction: column;
    gap: 16px;
  }
}
</style>
