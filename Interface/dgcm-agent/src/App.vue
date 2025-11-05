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
            :class="{ active: activePanel === 'editor' }"
            @click="activePanel = 'editor'"
          >
            <el-icon class="menu-icon"><Edit /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Editor</span>
          </div>
          
          <div 
            class="menu-item"
            :class="{ active: activePanel === 'simulation' }"
            @click="activePanel = 'simulation'"
          >
            <el-icon class="menu-icon"><TrendCharts /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Simulation</span>
          </div>
          
          <div 
            class="menu-item"
            :class="{ active: activePanel === 'comparison' }"
            @click="activePanel = 'comparison'"
          >
            <el-icon class="menu-icon"><Rank /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Comparison</span>
          </div>

          <div 
            class="menu-item"
            :class="{ active: activePanel === 'overview' }"
            @click="activePanel = 'overview'"
          >
            <el-icon class="menu-icon"><DataAnalysis /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Overview</span>
          </div>
        </div>
      </div>

      <!-- Main Content: 2-row layout -->
      <div class="main-content">
        <!-- TOP ROW: Graph + Filters -->
        <div class="top-row">
          <!-- Graph Visualization (Always Visible/Pinned) -->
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

          <!-- RIGHT: Filters Section (Always Visible, Pinned) -->
          <div class="filters-section">
            <div class="section-header-compact">
              <h3 class="section-title-compact">
                <el-icon><Filter /></el-icon>
                Filters
              </h3>
            </div>
            
            <div class="filters-content">
              <el-radio-group v-model="filterMode" size="small" class="filter-mode-buttons">
                <el-radio-button label="lag">Lag</el-radio-button>
                <el-radio-button label="expert">Expert</el-radio-button>
                <el-radio-button label="confidence">Confidence</el-radio-button>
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

              <div v-else class="filter-placeholder">
                <el-text size="small" type="info">{{ filterMode === 'expert' ? 'Expert' : 'Confidence' }} filter coming soon</el-text>
          </div>
          </div>
      </div>
          </div>

        <!-- BOTTOM ROW: Dynamic Panel (Full Width) -->
          <div class="bottom-row">
          <div class="dynamic-panel">
            <!-- Editor Panel (Node/Edge Editor) -->
            <div v-show="activePanel === 'editor'" class="panel-content">
              <div class="panel-header">
                <h3 class="panel-title">
                  <el-icon><Edit /></el-icon>
                  {{ selected.type === 'node' ? 'Node' : selected.type === 'edge' ? 'Edge' : 'Properties' }} Editor
                </h3>
      </div>

              <div class="panel-body">
          <div v-if="selected.type==='node'">
                  <div class="selected-info">
                    <el-tag type="success" size="large" effect="dark">
                      <el-icon><Avatar /></el-icon>
                      {{ selected.id }}
                    </el-tag>
            </div>
            <NodeEditorTable 
              ref="nodeEditor"
              @save-node="handleSaveNode"
              @cancel-node="handleCancelNode"
            />
          </div>
          <div v-else-if="selected.type==='edge'">
                  <div class="selected-info">
                    <el-tag type="warning" size="large" effect="dark">
                      <el-icon><Connection /></el-icon>
                      {{ getEdgeLabel(selected.id) }}
                    </el-tag>
            </div>
            <EdgeEditorTable 
              ref="edgeEditor"
              @save-edge="handleSaveEdge"
              @cancel-edge="handleCancelEdge"
            />
          </div>
                <div v-else class="empty-state-panel">
                  <el-empty description="Select a node or edge to edit" :image-size="60" />
          </div>
              </div>
      </div>
      
            <!-- Simulation Panel -->
            <div v-show="activePanel === 'simulation'" class="panel-content">
              <div class="panel-header">
                <h3 class="panel-title">
                  <el-icon><TrendCharts /></el-icon>
                  Simulation
                </h3>
                <div class="panel-actions">
                  <el-text size="small" class="action-label">Length:</el-text>
                  <el-input-number v-model="simLength" :min="0" :step="50" size="small" style="width: 100px;" />
                  <el-button type="primary" size="small" @click="simulate" :icon="VideoPlay">Run</el-button>
                </div>
    </div>

              <div class="panel-body">
                <div ref="plotContainer" class="plot-container-panel"></div>
              </div>
            </div>

            <!-- Comparison Panel -->
            <div v-show="activePanel === 'comparison'" class="panel-content">
              <div class="panel-header">
                <h3 class="panel-title">
                  <el-icon><Rank /></el-icon>
                  Algorithm Comparison
                </h3>
              </div>
              
              <div class="panel-body">
                <AlgorithmComparison 
                  :expert-edges="edgesDS ? edgesDS.get() : []"
                  @accept-edge="handleAcceptEdge"
                  @update-edge-lag="handleUpdateEdgeLag"
                />
              </div>
            </div>

            <!-- Overview Panel -->
            <div v-show="activePanel === 'overview'" class="panel-content">
              <div class="panel-header">
                <h3 class="panel-title">
                  <el-icon><DataAnalysis /></el-icon>
                  Graph Overview
                </h3>
              </div>
              
              <div class="panel-body">
                <div class="stats-grid-compact">
                  <div class="stat-card-compact">
                    <div class="stat-icon-compact" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                      <el-icon><Avatar /></el-icon>
                    </div>
                    <div class="stat-details-compact">
                      <div class="stat-value">{{ nodesDS ? nodesDS.length : 0 }}</div>
                      <div class="stat-label">Nodes</div>
                    </div>
                  </div>

                  <div class="stat-card-compact">
                    <div class="stat-icon-compact" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                      <el-icon><Connection /></el-icon>
                    </div>
                    <div class="stat-details-compact">
                      <div class="stat-value">{{ edgesDS ? edgesDS.length : 0 }}</div>
                      <div class="stat-label">Edges</div>
                    </div>
                  </div>

                  <div class="stat-card-compact">
                    <div class="stat-icon-compact" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                      <el-icon><Timer /></el-icon>
                    </div>
                    <div class="stat-details-compact">
                      <div class="stat-value">{{ lags.length }}</div>
                      <div class="stat-label">Lags</div>
                    </div>
                  </div>
                </div>

                <el-descriptions :column="1" border style="margin-top: 16px;" size="small">
                  <el-descriptions-item label="Current Graph">{{ selectedGraph || 'None' }}</el-descriptions-item>
                  <el-descriptions-item label="Edit Mode">
                    <el-tag :type="editMode ? 'success' : 'info'" size="small">{{ editMode ? 'Enabled' : 'Disabled' }}</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="Unsaved Changes">
                    <el-tag :type="hasUnsavedChanges ? 'warning' : 'success'" size="small">{{ hasUnsavedChanges ? 'Yes' : 'No' }}</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="Lag Range">{{ minLag }} - {{ maxLag }}</el-descriptions-item>
                  <el-descriptions-item label="Filter Mode">{{ filterMode }}</el-descriptions-item>
                </el-descriptions>
              </div>
            </div>
          </div>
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
import { markRaw } from 'vue'
import { Network, DataSet, DataView } from 'vis-network/standalone/umd/vis-network'
import Plotly from 'plotly.js/dist/plotly'
import apiClient from '@/axiosConfig.js'
import NodeEditorTable from '@/containers/NodeEditorTable.vue'
import EdgeEditorTable from '@/containers/EdgeEditorTable.vue'
import AlgorithmComparison from '@/containers/AlgorithmComparison.vue'

export default {
  name: 'App',
  components: {
    NodeEditorTable,
    EdgeEditorTable,
    AlgorithmComparison
  },
  data() {
    return {
      // Dashboard
      sidebarCollapsed: false,
      activePanel: 'editor', // Which panel is shown in right column
      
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
        this.availableGraphs = res.data || []
      }).catch(err => {
        console.error('Error fetching graphs:', err)
        this.availableGraphs = []
      })
    },

    loadSelected() {
      apiClient.post('/load_graph', { graph_name: this.selectedGraph }).then(res => {
        const pkg = res.data
        // Mark DataSets as non-reactive to prevent Vue proxy issues
        this.nodesDS = markRaw(new DataSet(pkg.graph.nodes))
        this.edgesDS = markRaw(new DataSet(pkg.graph.edges))
        this.lags = pkg.lags || []
        if (this.lags.length > 0) {
          this.minLag = Math.min(...this.lags)
          this.maxLag = Math.max(...this.lags)
          this.lagRange = [this.minLag, this.maxLag]
        } else {
          this.minLag = 0; this.maxLag = 0; this.lagRange = [0, 0]
        }

        this.editMode = false
        this.renderNetwork()
        this.loadDialogVisible = false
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
      if (!container) return
      
      const options = {
        manipulation: { enabled: this.editMode },
        interaction: { hover: true },
        physics: {
          stabilization: {
            enabled: true,
            iterations: 100
          }
        },
        layout: {
          improvedLayout: false
        }
      }
      const filter = (edge) => edge.lag >= this.lagRange[0] && edge.lag <= this.lagRange[1]
      this.edgesView = markRaw(new DataView(this.edgesDS, { filter }))
      
      if (!this.network) {
        // Use markRaw to prevent Vue reactivity from wrapping the network instance
        // This prevents "Cannot read private member" errors when Vue tries to proxy it
        this.network = markRaw(new Network(container, { nodes: this.nodesDS, edges: this.edgesView }, options))
        
        // Stop physics after stabilization to prevent continuous movement
        this.network.once('stabilizationIterationsDone', () => {
          this.network.setOptions({ physics: false })
        })
        
        this.network.on('select', params => {
          if (params.nodes.length > 0) {
            this.handleNodeSelection(params.nodes[0])
          } 
          else if (params.edges.length > 0) {
            this.handleEdgeSelection(params.edges[0])
          }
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
      this.activePanel = 'editor' // Switch to editor panel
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
      this.activePanel = 'editor' // Switch to editor panel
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
        const nodeId = data.nodeName
        const updateData = {
          id: nodeId,
          label: nodeId,
          ...data.attr
        }
        this.nodesDS.update(updateData)
        this.$message.success(`Node "${nodeId}" updated successfully`)
        this.hasUnsavedChanges = true
      }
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
      }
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
      
      const newEdge = {
        id: `${edge.from}-${edge.to}-${edge.lag}`,
        from: edge.from,
        to: edge.to,
        lag: edge.lag,
        label: `lag ${edge.lag}`,
        arrows: 'to',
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
      const edgeId = `${from}-${to}-${lag}`
      const existingEdge = this.edgesDS.get(edgeId)
      
      if (existingEdge) {
        this.edgesDS.update({
          id: edgeId,
          lag: newLag,
          label: `lag ${newLag}`
        })
        this.hasUnsavedChanges = true
        this.$message.success(`Updated lag for ${from} → ${to} from ${lag} to ${newLag}`)
      }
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
  background: #F8FAFB;
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
  font-size: 14px;
  color: #2D3748;
  display: flex;
  flex-direction: column;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Dashboard Header */
.dashboard-header {
  height: 64px;
  background: linear-gradient(135deg, #0066B3 0%, #004F8C 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 32px;
  box-shadow: 0 2px 12px rgba(0, 102, 179, 0.15);
  position: sticky;
  top: 0;
  z-index: 1000;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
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
  color: white;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.15));
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  color: white;
  letter-spacing: -0.5px;
}

.header-subtitle {
  color: rgba(255, 255, 255, 0.9);
  font-size: 13px;
  font-weight: 500;
  letter-spacing: 0.2px;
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
  z-index: 100;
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
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: #4A5966;
  font-weight: 500;
  font-size: 14px;
}

.menu-item:hover {
  background: #F1F4F7;
  color: #0066B3;
  transform: translateX(3px);
}

.menu-item.active {
  background: linear-gradient(135deg, #0066B3 0%, #004F8C 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(0, 102, 179, 0.2);
  font-weight: 600;
}

.menu-icon {
  font-size: 20px;
  flex-shrink: 0;
}

.menu-text {
  white-space: nowrap;
}

/* Main Content: 2-row layout */
.main-content {
  display: flex; 
  flex-direction: column; 
  flex: 1;
  gap: 16px;
  padding: 16px;
  overflow: hidden;
}

/* Top Row: Graph + Filters */
.top-row {
  flex: 1;
  display: flex;
  gap: 16px;
  overflow: hidden;
  min-height: 0;
  max-height: calc(100vh - 64px - 520px - 48px); /* viewport - header - bottom row - padding */
}

/* Graph Section (Left side of top row) */
.graph-section {
  flex: 1;
  display: flex; 
  flex-direction: column; 
  background: white;
  border-radius: 12px; 
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  min-height: 0;
  max-height: 100%;
  height: 100%;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 20px;
  border-bottom: 2px solid #00A19A;
  background: linear-gradient(135deg, #00A19A 0%, #007D77 100%);
  flex-shrink: 0;
}

.header-left-section {
  display: flex; 
  align-items: center; 
  gap: 12px;
}

.section-title { 
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: white;
  margin: 0;
  letter-spacing: -0.2px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.graph-wrapper {
  flex: 1;
  padding: 16px;
  overflow: hidden;
  min-height: 0; /* Important: allows flex child to shrink below content size */
  max-height: 100%;
  position: relative;
}

.graph-container { 
  width: 100%;
  height: 100%;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  min-height: 0; /* Prevent uncontrolled growth */
  max-height: 100%;
}

/* Filters Section (Right side of top row, Pinned) */
.filters-section {
  width: 320px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
}

/* Bottom Row: Dynamic Panel (Full Width) */
.bottom-row {
  height: 520px;
  flex-shrink: 0;
}

.section-header-compact {
  padding: 12px 16px;
  border-bottom: 2px solid #E67E50;
  background: linear-gradient(135deg, #E67E50 0%, #D55F2E 100%);
}

.section-title-compact {
  display: flex; 
  align-items: center; 
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: white;
  margin: 0;
  letter-spacing: -0.1px;
}

.filters-content {
  padding: 16px;
}

.filter-mode-buttons {
  width: 100%;
  display: flex;
  margin-bottom: 16px;
}

.filter-mode-buttons :deep(.el-radio-button) {
  flex: 1;
}

.filter-mode-buttons :deep(.el-radio-button__inner) {
  width: 100%;
  padding: 8px;
  font-size: 13px;
  font-weight: 500;
}

.lag-controls {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.lag-row { 
  display: flex; 
  align-items: center; 
  gap: 10px; 
}

.to-label { 
  color: #687783;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.2px;
}

.lag-slider-wrap {
  padding: 0 8px;
}

.filter-placeholder {
  padding: 16px;
  text-align: center;
  background: #f7fafc;
  border-radius: 8px;
}

/* Dynamic Panel (Bottom row, full width, Changes based on sidebar) */
.dynamic-panel {
  width: 100%;
  height: 100%;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.panel-content {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

.panel-header {
  padding: 12px 16px;
  border-bottom: 2px solid #3D8FD1;
  background: linear-gradient(135deg, #3D8FD1 0%, #0066B3 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.panel-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: white;
  margin: 0;
  letter-spacing: -0.1px;
}

.panel-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.action-label {
  color: white;
  font-weight: 600;
  font-size: 13px;
}

.panel-body {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

.selected-info {
  margin-bottom: 16px;
  display: flex;
  justify-content: center;
}

.empty-state-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}

.plot-container-panel {
  width: 100%;
  min-height: 300px;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}

/* Stats Grid Compact */
.stats-grid-compact {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  margin-bottom: 16px;
}

.stat-card-compact {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 8px;
  transition: all 0.2s ease;
}

.stat-card-compact:hover {
  transform: translateX(4px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.stat-icon-compact {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 22px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  flex-shrink: 0;
}

.stat-details-compact {
  flex: 1;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #2d3748;
  line-height: 1.2;
}

.stat-label {
  font-size: 12px;
  color: #687783;
  font-weight: 500;
  margin-top: 2px;
  letter-spacing: 0.3px;
}

/* ========================================
   BUTTON STYLES - Consistent Design System
   ======================================== */

/* Default Buttons */
:deep(.el-button) {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
  font-size: 14px;
  font-weight: 500;
  border-radius: 6px;
  padding: 9px 16px;
  transition: all 0.2s ease;
  letter-spacing: 0.2px;
}

:deep(.el-button--small) {
  font-size: 13px;
  padding: 7px 12px;
}

:deep(.el-button--large) {
  font-size: 15px;
  padding: 11px 20px;
}

/* Default Button */
:deep(.el-button--default) {
  background: white;
  border: 1px solid #D1D8DD;
  color: #4A5966;
}

:deep(.el-button--default:hover) {
  background: #F8FAFB;
  border-color: #0066B3;
  color: #0066B3;
}

:deep(.el-button--default:active) {
  background: #F1F4F7;
  border-color: #004F8C;
}

/* Primary Button (Blue) */
:deep(.el-button--primary) {
  background: linear-gradient(135deg, #0066B3 0%, #004F8C 100%);
  border: none;
  color: white;
  box-shadow: 0 2px 4px rgba(0, 102, 179, 0.2);
}

:deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #3D8FD1 0%, #0066B3 100%);
  box-shadow: 0 3px 8px rgba(0, 102, 179, 0.3);
  transform: translateY(-1px);
}

:deep(.el-button--primary:active) {
  background: linear-gradient(135deg, #004F8C 0%, #003D6B 100%);
  transform: translateY(0);
}

:deep(.el-button--primary.is-disabled) {
  background: #D1D8DD;
  color: #9BA6B0;
  box-shadow: none;
}

/* Success Button (Green) */
:deep(.el-button--success) {
  background: linear-gradient(135deg, #2ECC71 0%, #27AE60 100%);
  border: none;
  color: white;
  box-shadow: 0 2px 4px rgba(46, 204, 113, 0.2);
}

:deep(.el-button--success:hover) {
  background: linear-gradient(135deg, #4DD888 0%, #2ECC71 100%);
  box-shadow: 0 3px 8px rgba(46, 204, 113, 0.3);
  transform: translateY(-1px);
}

:deep(.el-button--success:active) {
  background: linear-gradient(135deg, #27AE60 0%, #1E8449 100%);
  transform: translateY(0);
}

/* Warning Button (Amber) */
:deep(.el-button--warning) {
  background: linear-gradient(135deg, #F39C12 0%, #E67E22 100%);
  border: none;
  color: white;
  box-shadow: 0 2px 4px rgba(243, 156, 18, 0.2);
}

:deep(.el-button--warning:hover) {
  background: linear-gradient(135deg, #F5AB35 0%, #F39C12 100%);
  box-shadow: 0 3px 8px rgba(243, 156, 18, 0.3);
  transform: translateY(-1px);
}

:deep(.el-button--warning:active) {
  background: linear-gradient(135deg, #E67E22 0%, #CA6F1E 100%);
  transform: translateY(0);
}

/* Danger Button (Red) */
:deep(.el-button--danger) {
  background: linear-gradient(135deg, #E74C3C 0%, #C0392B 100%);
  border: none;
  color: white;
  box-shadow: 0 2px 4px rgba(231, 76, 60, 0.2);
}

:deep(.el-button--danger:hover) {
  background: linear-gradient(135deg, #EC7063 0%, #E74C3C 100%);
  box-shadow: 0 3px 8px rgba(231, 76, 60, 0.3);
  transform: translateY(-1px);
}

:deep(.el-button--danger:active) {
  background: linear-gradient(135deg, #C0392B 0%, #A93226 100%);
  transform: translateY(0);
}

/* Info Button (Teal) */
:deep(.el-button--info) {
  background: linear-gradient(135deg, #00A19A 0%, #007D77 100%);
  border: none;
  color: white;
  box-shadow: 0 2px 4px rgba(0, 161, 154, 0.2);
}

:deep(.el-button--info:hover) {
  background: linear-gradient(135deg, #33B4AE 0%, #00A19A 100%);
  box-shadow: 0 3px 8px rgba(0, 161, 154, 0.3);
  transform: translateY(-1px);
}

:deep(.el-button--info:active) {
  background: linear-gradient(135deg, #007D77 0%, #006660 100%);
  transform: translateY(0);
}

/* Text Buttons */
:deep(.el-button--text) {
  color: #0066B3;
  padding: 6px 12px;
  border: none;
  background: transparent;
}

:deep(.el-button--text:hover) {
  background: #F1F4F7;
  color: #004F8C;
}

/* Circle Buttons */
:deep(.el-button.is-circle) {
  padding: 8px;
  border-radius: 50%;
}

:deep(.el-button.is-circle.el-button--small) {
  padding: 6px;
}

/* Icon Buttons */
:deep(.el-button [class*="el-icon"]) {
  font-size: 16px;
}

:deep(.el-button--small [class*="el-icon"]) {
  font-size: 14px;
}

/* Button Groups */
:deep(.el-button-group .el-button) {
  border-radius: 0;
}

:deep(.el-button-group .el-button:first-child) {
  border-top-left-radius: 6px;
  border-bottom-left-radius: 6px;
}

:deep(.el-button-group .el-button:last-child) {
  border-top-right-radius: 6px;
  border-bottom-right-radius: 6px;
}

/* ========================================
   INPUT & FORM ELEMENTS - Consistent Design
   ======================================== */

/* Input Fields */
:deep(.el-input__wrapper) {
  border-radius: 6px;
  box-shadow: 0 0 0 1px #D1D8DD inset;
  transition: all 0.2s ease;
  font-size: 14px;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #9BA6B0 inset;
}

:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px #0066B3 inset;
}

:deep(.el-input__inner) {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
  font-size: 14px;
  color: #2D3748;
}

:deep(.el-input__inner::placeholder) {
  color: #9BA6B0;
}

/* Textarea */
:deep(.el-textarea__inner) {
  border-radius: 6px;
  border: 1px solid #D1D8DD;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
  font-size: 14px;
  color: #2D3748;
  transition: all 0.2s ease;
}

:deep(.el-textarea__inner:hover) {
  border-color: #9BA6B0;
}

:deep(.el-textarea__inner:focus) {
  border-color: #0066B3;
  box-shadow: 0 0 0 2px rgba(0, 102, 179, 0.1);
}

/* Select Dropdowns */
:deep(.el-select .el-input__wrapper) {
  border-radius: 6px;
}

:deep(.el-select-dropdown) {
  border-radius: 6px;
  border: 1px solid #E4E9ED;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

:deep(.el-select-dropdown__item) {
  font-size: 14px;
  padding: 8px 12px;
  color: #4A5966;
}

:deep(.el-select-dropdown__item:hover) {
  background: #F8FAFB;
  color: #0066B3;
}

:deep(.el-select-dropdown__item.selected) {
  color: #0066B3;
  font-weight: 600;
}

/* Radio Buttons */
:deep(.el-radio__input.is-checked .el-radio__inner) {
  background: #0066B3;
  border-color: #0066B3;
}

:deep(.el-radio__input.is-checked + .el-radio__label) {
  color: #0066B3;
}

:deep(.el-radio__label) {
  font-size: 14px;
  color: #4A5966;
}

/* Checkboxes */
:deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background: #0066B3;
  border-color: #0066B3;
}

:deep(.el-checkbox__input.is-checked + .el-checkbox__label) {
  color: #0066B3;
}

:deep(.el-checkbox__label) {
  font-size: 14px;
  color: #4A5966;
}

/* Switch */
:deep(.el-switch.is-checked .el-switch__core) {
  background-color: #0066B3;
}

:deep(.el-switch__label) {
  color: white;
  font-weight: 500;
  font-size: 13px;
}

:deep(.el-switch__label.is-active) {
  color: white;
}

/* Sliders */
:deep(.el-slider__runway) {
  background: #E4E9ED;
  height: 6px;
  border-radius: 3px;
}

:deep(.el-slider__bar) {
  background: linear-gradient(90deg, #0066B3 0%, #004F8C 100%);
  height: 6px;
  border-radius: 3px;
}

:deep(.el-slider__button) {
  width: 18px;
  height: 18px;
  border: 2px solid #0066B3;
  box-shadow: 0 2px 6px rgba(0, 102, 179, 0.2);
}

:deep(.el-slider__button:hover) {
  transform: scale(1.15);
  box-shadow: 0 3px 8px rgba(0, 102, 179, 0.3);
}

/* Input Number */
:deep(.el-input-number) {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
}

:deep(.el-input-number .el-input__wrapper) {
  border-radius: 6px;
}

/* Tags */
:deep(.el-tag) {
  border-radius: 4px;
  font-size: 13px;
  padding: 4px 10px;
  font-weight: 500;
}

:deep(.el-tag--primary) {
  background: rgba(0, 102, 179, 0.1);
  border-color: #0066B3;
  color: #0066B3;
}

:deep(.el-tag--success) {
  background: rgba(46, 204, 113, 0.1);
  border-color: #2ECC71;
  color: #27AE60;
}

:deep(.el-tag--warning) {
  background: rgba(243, 156, 18, 0.1);
  border-color: #F39C12;
  color: #E67E22;
}

:deep(.el-tag--danger) {
  background: rgba(231, 76, 60, 0.1);
  border-color: #E74C3C;
  color: #C0392B;
}

:deep(.el-tag--info) {
  background: rgba(0, 161, 154, 0.1);
  border-color: #00A19A;
  color: #007D77;
}

/* Responsive Design */
@media (max-width: 1400px) {
  .filters-section {
    width: 280px;
  }
}

@media (max-width: 1200px) {
  .sidebar.collapsed {
    width: 0;
  }
  
  .top-row {
    flex-direction: column;
  }
  
  .filters-section {
    width: 100%;
    height: auto;
    flex-shrink: 1;
  }
  
  .graph-section {
    min-height: 300px;
  }
  
  .bottom-row {
    min-height: 520px;
    height: auto;
  }
}
</style>


