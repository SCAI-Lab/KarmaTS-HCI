<template>
  <div id="app">
    <!-- Dashboard Header -->
    <div class="dashboard-header">
      <div class="header-left">
        <div class="logo-container">
          <el-icon class="logo-icon"><Histogram /></el-icon>
          <span class="logo-text">KarmaTS</span>
        </div>
        <el-divider direction="vertical" class="header-divider" />
        <span class="header-subtitle">Time‑series simulation with causal dynamics</span>
      </div>
      <div class="header-right">
        <ThemeSelector />
        <el-badge :value="hasUnsavedChanges ? '!' : ''" class="item" :hidden="!hasUnsavedChanges">
          <el-button :icon="Document" circle />
        </el-badge>
        <el-dropdown>
          <el-avatar :size="36" class="user-avatar" style="cursor: pointer;">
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
            <span class="menu-text" v-show="!sidebarCollapsed">Graph Editor</span>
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
            <span class="menu-text" v-show="!sidebarCollapsed">Algorithms</span>
          </div>

          <div 
            class="menu-item"
            :class="{ active: activePanel === 'overview' }"
            @click="activePanel = 'overview'"
          >
            <el-icon class="menu-icon"><DataAnalysis /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Overview</span>
          </div>

          <div 
            class="menu-item"
            :class="{ active: activePanel === 'realdata' }"
            @click="activePanel = 'realdata'"
          >
            <el-icon class="menu-icon"><Connection /></el-icon>
            <span class="menu-text" v-show="!sidebarCollapsed">Real-world data</span>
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
                  Graph
                </h2>
                <el-tag v-if="selectedGraph" type="info" size="small">{{ selectedGraph }}</el-tag>
                <el-tag v-if="graphMeta.is_placeholder" type="warning" size="small">
                  {{ graphMeta.placeholder_label || 'Placeholder' }}
                </el-tag>
              </div>
              <div class="header-actions">
                <el-switch v-model="editMode" active-text="Edit" inactive-text="View" size="small" />
                <el-button @click="openLoadDialog" size="small" :icon="FolderOpened">Load</el-button>
                <el-button @click="createNewGraph" size="small" :icon="Plus">New</el-button>
                <el-button type="primary" size="small" :disabled="!hasUnsavedChanges" @click="saveCurrentGraph">
                  <el-icon><Upload /></el-icon>
                  Save
                </el-button>
              </div>
            </div>
            
            <div class="graph-wrapper">
              <div ref="graphContainer" class="graph-container"></div>
            </div>
          </div>

          <!-- Resize Handle (Horizontal) -->
          <div 
            class="resize-handle resize-handle-horizontal"
            @mousedown="startHorizontalResize"
            :class="{ 'resizing': isHorizontalResizing }"
          ></div>

          <!-- RIGHT: Filters Section (Always Visible, Pinned) -->
          <div class="filters-section" :style="{ width: filtersWidth + 'px' }">
            <div class="filters-header">
              <h3 class="filters-title">
                <el-icon><Filter /></el-icon>
                Filters
              </h3>
            </div>
            
            <div class="filters-content">
              <el-radio-group v-model="filterMode" size="small" class="filter-mode-buttons" @change="applyLagFilter">
                <el-radio-button label="lag">Lag</el-radio-button>
                <el-radio-button label="expert">Expert</el-radio-button>
                <el-radio-button label="confidence">Confidence</el-radio-button>
          </el-radio-group>

          <div v-if="filterMode==='lag'" class="lag-controls">
            <!-- Use checkboxes when unique values <= 6 -->
            <div v-if="useLagCheckboxes" class="lag-checkboxes single-col">
              <el-checkbox-group v-model="lagSelectedSet" @change="applyLagFilter">
                <el-checkbox v-for="l in uniqueLags" :key="l" :label="l">{{ l }}</el-checkbox>
              </el-checkbox-group>
            </div>
            <!-- Otherwise use range slider + inputs -->
            <div v-else>
            <div class="lag-row">
              <el-input-number v-model="lagRange[0]" :min="minLag" :max="lagRange[1]" :step="1" size="small" />
              <span class="to-label">to</span>
              <el-input-number v-model="lagRange[1]" :min="lagRange[0]" :max="maxLag" :step="1" size="small" />
            </div>
            <div class="lag-slider-wrap">
              <el-slider v-model="lagRange" range :min="minLag" :max="maxLag" @change="applyLagFilter" />
            </div>
          </div>
          </div>

          <div v-else-if="filterMode==='expert'" class="expert-controls single-col">
            <el-text size="small" type="info" style="margin-bottom:8px; display:block;">Select virtual experts</el-text>
            <el-checkbox-group v-model="selectedExperts" @change="applyLagFilter">
              <el-checkbox v-for="ex in expertOptions" :key="ex" :label="ex">{{ ex }}</el-checkbox>
            </el-checkbox-group>
      </div>

          <div v-else-if="filterMode==='confidence'" class="confidence-controls">
            <div class="lag-row">
              <el-input-number v-model="confidenceRange[0]" :min="0" :max="confidenceRange[1]" :step="0.01" size="small" />
              <span class="to-label">to</span>
              <el-input-number v-model="confidenceRange[1]" :min="confidenceRange[0]" :max="1" :step="0.01" size="small" />
          </div>
            <div class="lag-slider-wrap">
              <el-slider v-model="confidenceRange" range :min="0" :max="1" :step="0.01" @change="applyLagFilter" />
        </div>
            </div>
          </div>
        </div>
        </div>

        <!-- Resize Handle (Vertical) -->
        <div 
          class="resize-handle resize-handle-vertical"
          @mousedown.stop="startVerticalResize"
          @click.stop
          :class="{ 'resizing': isVerticalResizing }"
        ></div>

        <!-- BOTTOM ROW: Dynamic Panel (Full Width) -->
          <div class="bottom-row" :style="bottomRowHeight ? { height: bottomRowHeight + 'px' } : {}">
          <div class="dynamic-panel">
            <!-- Graph Editor Panel (Node/Edge) -->
            <div v-show="activePanel === 'editor'" class="panel-content">
              <div class="panel-header">
                <h3 class="panel-title">
                  <el-icon><Edit /></el-icon>
                  Graph Editor
                </h3>
      </div>

              <div class="panel-body">
          <div v-if="selected.type==='node'" class="editor-panel-slot">
            <NodeEditorTable 
              ref="nodeEditor"
              @save-node="handleSaveNode"
              @cancel-node="handleCancelNode"
            />
          </div>
          <div v-else-if="selected.type==='edge'" class="editor-panel-slot">
            <EdgeEditorTable 
              ref="edgeEditor"
              :u="selectedEdgeFrom"
              :v="selectedEdgeTo"
              @save-edge="handleSaveEdge"
              @cancel-edge="handleCancelEdge"
            />
          </div>
                <div v-else class="editor-panel-slot empty-state-panel">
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
                  <el-text size="small" class="action-label">Time steps:</el-text>
                  <el-input-number v-model="simLength" :min="0" :step="50" size="small" style="width: 100px;" />
                  <el-button type="primary" size="small" @click="simulate" :icon="VideoPlay">Run</el-button>
                </div>
    </div>

              <div class="panel-body">
                <el-alert
                  v-if="simulationBridgeMeta.is_placeholder"
                  :title="simulationBridgeMeta.message"
                  type="warning"
                  :closable="false"
                  show-icon
                  style="margin-bottom: 12px;" />
                <div ref="plotContainer" class="plot-container-panel"></div>
                <div v-if="simulationCompleted" style="margin-top: 8px;">
                  <el-card shadow="never" body-style="padding: 4px 6px;">
                    <div style="display:flex; align-items:center; gap: 4px; flex-wrap: nowrap;">
                      <el-text size="small" class="action-label" style="color:#374151;">Causal discovery:</el-text>
                      <el-select v-model="selectedAlgorithm" placeholder="Select algorithm" size="small" style="width: 90px;">
                        <el-option v-for="algo in availableAlgorithms" :key="algo" :label="algo" :value="algo" />
                      </el-select>
                      <el-text size="small" type="info">Min confidence</el-text>
                      <el-input-number v-model="minDiscoveryConfidence" :min="0" :max="1" :step="0.01" :precision="2" size="small" controls-position="right" style="width: 90px;" />
                      <el-button type="primary" size="small" :loading="isDiscoveryRunning" @click="runCausalDiscovery" :icon="VideoPlay">Run</el-button>
                      <el-button v-if="showResultsAvailable" size="small" @click="goToResults" :icon="Rank">Show results</el-button>
                    </div>
                  </el-card>
                </div>
              </div>
            </div>

            <!-- Algorithms Panel -->
            <div v-show="activePanel === 'comparison'" class="panel-content">
              <div class="panel-header">
                <h3 class="panel-title">
                  <el-icon><Rank /></el-icon>
                  Algorithms
                </h3>
              </div>
              
              <div class="panel-body">
                <el-alert
                  v-if="activeDiscoveryBridgeMeta.is_placeholder"
                  :title="activeDiscoveryBridgeMeta.message"
                  type="warning"
                  :closable="false"
                  show-icon
                  style="margin-bottom: 12px;" />
                <div v-if="Object.keys(discoveryResultsByAlgorithm).length > 0">
                  <el-collapse v-model="activeAlgoAccordion" accordion>
                    <el-collapse-item 
                      v-for="(results, algo) in discoveryResultsByAlgorithm" 
                      :key="algo" 
                      :name="algo"
                      :title="algo">
                      <el-table 
                        :data="getDiscoveryRows(results)" 
                        size="small" 
                        border 
                        :stripe="true"
                        :fit="true"
                        style="width: 100%">
                        <el-table-column prop="from" label="from" align="center" header-align="center" />
                        <el-table-column prop="to" label="to" align="center" header-align="center" />
                        <el-table-column prop="lag" label="lag" align="center" header-align="center" />
                        <el-table-column label="confidence" align="center" header-align="center">
                          <template #default="scope">
                            {{ (scope.row.confidence * 100).toFixed(0) }}%
                          </template>
                        </el-table-column>
                        <el-table-column label="action" align="center" header-align="center">
                          <template #default="scope">
                            <el-button 
                              v-if="!isEdgeIntegrated(scope.row, algo)" 
                              size="small" 
                              type="primary" 
                              @click="integrateDiscoveredEdge(scope.row, algo)">
                              Integrate
                            </el-button>
                            <el-button 
                              v-else 
                              size="small" 
                              type="danger" 
                              @click="removeIntegratedEdge(scope.row, algo)">
                              Remove
                            </el-button>
                          </template>
                        </el-table-column>
                      </el-table>
                    </el-collapse-item>
                  </el-collapse>
                </div>
                <div v-else class="empty-state-panel">
                  <el-empty description="Run a discovery and click Show results" :image-size="60" />
                </div>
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
                <el-alert
                  v-if="graphMeta.is_placeholder && graphMeta.placeholder_message"
                  :title="graphMeta.placeholder_message"
                  type="warning"
                  :closable="false"
                  show-icon
                  style="margin-bottom: 12px;" />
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
                  <el-descriptions-item label="Graph Source">{{ graphMeta.source || 'unknown' }}</el-descriptions-item>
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

            <!-- Real-world Data Panel -->
            <div v-show="activePanel === 'realdata'" class="panel-content">
              <div class="panel-header">
                <h3 class="panel-title">
                  <el-icon><Connection /></el-icon>
                  Real-world Data
                </h3>
              </div>
              <div class="panel-body">
                <div class="empty-state-panel">
                  <el-empty description="Connect and explore real datasets (coming soon)" :image-size="60" />
                </div>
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
import NodeEditorTable from '@/containers/NodeEditorTable.vue'
import EdgeEditorTable from '@/containers/EdgeEditorTable.vue'
import ThemeSelector from '@/components/ThemeSelector.vue'
import { useTheme } from '@/composables/useTheme'
import {
  DEFAULT_DISCOVERY_ALGORITHMS,
  createGraph,
  getDiscoveryResults,
  listGraphs,
  loadGraph,
  runDiscovery,
  saveGraph,
  simulateGraph,
  uploadGraph
} from '@/api/teamABridge.js'
import {
  buildGraphPayload,
  deriveNodeRange,
  enrichEdgeWithNodeContext,
  makeStandardEdgeId
} from '@/utils/graphSnapshot.js'
import { 
  Plus,
  VideoPlay,
  Expand, 
  Fold, 
  FolderOpened,
  Document,
  User,
  Setting,
  QuestionFilled,
  Histogram,
  Share,
  Upload,
  Filter,
  Edit,
  Avatar,
  Connection,
  TrendCharts,
  Rank,
  DataAnalysis
} from '@element-plus/icons-vue'

export default {
  name: 'App',
  components: {
    NodeEditorTable,
    EdgeEditorTable,
    ThemeSelector
  },
  data() {
    return {
      // Icons
      Plus,
      VideoPlay,
      Expand,
      Fold,
      FolderOpened,
      Document,
      User,
      Setting,
      QuestionFilled,
      Histogram,
      Share,
      Upload,
      Filter,
      Edit,
      Avatar,
      Connection,
      TrendCharts,
      Rank,
      DataAnalysis,
      // Dashboard
      sidebarCollapsed: false,
      activePanel: 'editor', // Which panel is shown in right column
      
      // Resize state
      isHorizontalResizing: false,
      isVerticalResizing: false,
      filtersWidth: parseInt(localStorage.getItem('karmats-filters-width')) || 320,
      bottomRowHeight: parseInt(localStorage.getItem('karmats-bottom-height')) || null,
      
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
      // Lag filter (checkbox variant)
      lagSelectedSet: [],
      
      // Expert mock + selection
      expertOptions: ['Virtual Expert A', 'Virtual Expert B', 'Virtual Expert C'],
      selectedExperts: ['Virtual Expert A', 'Virtual Expert B', 'Virtual Expert C'],
      edgeExpertMap: {}, // edgeId -> [experts]

      // Confidence mock + range
      edgeConfidenceMap: {}, // edgeId -> [0,1]
      confidenceRange: [0, 1],

      // selection
      selected: { type: null, id: null },
      selectedEdgeFrom: '',
      selectedEdgeTo: '',
      pendingGraphAction: null,

      // toolbar
      editMode: true,
      hasUnsavedChanges: false,
      statusText: '',
      graphMeta: {
        graph_name: '',
        source: '',
        is_placeholder: false,
        placeholder_label: null,
        placeholder_message: null
      },

      // load dialog
      loadDialogVisible: false,
      loadTab: 'existing',
      availableGraphs: [],
      selectedGraph: '',

      // simulate
      simLength: 100,
      simulationCompleted: false,
      simulationBridgeMeta: {},

      // discovery toolbar
      availableAlgorithms: [...DEFAULT_DISCOVERY_ALGORITHMS],
      selectedAlgorithm: '',
      isDiscoveryRunning: false,
      minDiscoveryConfidence: 0.5,
      // discovery results state
      lastDiscoveryResults: null,
      showResultsAvailable: false,
      integratedEdgeIds: new Set(), // Track integrated edges for reactivity
      discoveryResultsByAlgorithm: {}, // algo -> results
      activeAlgoAccordion: '',
      discoveryBridgeMetaByAlgorithm: {},
      discoveryJobByAlgorithm: {},
    }
  },
  computed: {
    uniqueLags() {
      return Array.from(new Set(this.lags || [])).sort((a, b) => a - b)
    },
    useLagCheckboxes() {
      return this.uniqueLags.length > 0 && this.uniqueLags.length <= 6
    },
    activeDiscoveryBridgeMeta() {
      if (this.activeAlgoAccordion && this.discoveryBridgeMetaByAlgorithm[this.activeAlgoAccordion]) {
        return this.discoveryBridgeMetaByAlgorithm[this.activeAlgoAccordion]
      }

      if (this.lastDiscoveryResults?.algorithm) {
        return this.discoveryBridgeMetaByAlgorithm[this.lastDiscoveryResults.algorithm] || this.lastDiscoveryResults.bridge_meta || {}
      }

      return {}
    },
    discoveryTableRows() { // legacy, not used now
      if (!this.lastDiscoveryResults || !Array.isArray(this.lastDiscoveryResults.edges)) return []
      return this.lastDiscoveryResults.edges
        .filter(e => typeof e.confidence !== 'number' || e.confidence >= this.minDiscoveryConfidence)
    }
  },
  methods: {
    getDiscoveryRows(results) {
      if (!results || !Array.isArray(results.edges)) return []
      return results.edges.filter(e => typeof e.confidence !== 'number' || e.confidence >= this.minDiscoveryConfidence)
    },
    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
    },

    startHorizontalResize(e) {
      this.isHorizontalResizing = true
      document.body.style.cursor = 'col-resize'
      document.body.style.userSelect = 'none'
      const startX = e.clientX
      const startWidth = this.filtersWidth

      const handleMouseMove = (e) => {
        const delta = startX - e.clientX // Inverted because we're resizing from the left
        let newWidth = startWidth + delta
        
        // Constraints
        if (newWidth < 200) newWidth = 200
        if (newWidth > 600) newWidth = 600
        
        this.filtersWidth = newWidth
        localStorage.setItem('karmats-filters-width', newWidth.toString())
      }

      const handleMouseUp = () => {
        this.isHorizontalResizing = false
        document.body.style.cursor = ''
        document.body.style.userSelect = ''
        document.removeEventListener('mousemove', handleMouseMove)
        document.removeEventListener('mouseup', handleMouseUp)
      }

      document.addEventListener('mousemove', handleMouseMove)
      document.addEventListener('mouseup', handleMouseUp)
      e.preventDefault()
    },

    startVerticalResize(e) {
      this.isVerticalResizing = true
      document.body.style.cursor = 'row-resize'
      document.body.style.userSelect = 'none'
      const startY = e.clientY
      const topRow = this.$el.querySelector('.top-row')
      const bottomRow = this.$el.querySelector('.bottom-row')
      const mainContent = this.$el.querySelector('.main-content')
      
      if (!topRow || !bottomRow || !mainContent) return
      
      const startHeight = bottomRow.offsetHeight
      const mainContentHeight = mainContent.offsetHeight

      const handleMouseMove = (e) => {
        const delta = e.clientY - startY
        let newHeight = startHeight + delta
        
        // Constraints - ensure both panels have minimum space
        const minTopHeight = 400
        const minBottomHeight = 300
        const maxBottomHeight = mainContentHeight - minTopHeight - 40 // 40px for gap
        
        if (newHeight < minBottomHeight) newHeight = minBottomHeight
        if (newHeight > maxBottomHeight) newHeight = maxBottomHeight
        
        this.bottomRowHeight = newHeight
        localStorage.setItem('karmats-bottom-height', newHeight.toString())
      }

      const handleMouseUp = () => {
        this.isVerticalResizing = false
        document.body.style.cursor = ''
        document.body.style.userSelect = ''
        document.removeEventListener('mousemove', handleMouseMove)
        document.removeEventListener('mouseup', handleMouseUp)
      }

      document.addEventListener('mousemove', handleMouseMove)
      document.addEventListener('mouseup', handleMouseUp)
      e.preventDefault()
    },

    alertTodo(msg) {
      this.$alert(msg + ' — TODO', 'Not implemented', { confirmButtonText: 'OK' })
    },

    serializeTitle(payload) {
      try {
        return JSON.stringify(payload)
      } catch (error) {
        return String(payload)
      }
    },

    buildNodeRecord(nodeName, attr = {}) {
      const record = {
        ...attr,
        id: nodeName,
        label: nodeName,
        shape: attr.shape || 'circle',
        mass: attr.mass ?? 0.5
      }

      if (record.type === 'continuous' && !record.range) {
        record.range = deriveNodeRange(record)
      }

      record.title = this.serializeTitle({
        ...record,
        title: undefined
      })
      return record
    },

    buildEdgeId(edgeData) {
      if (edgeData.source_algorithm) {
        return this.buildAlgorithmEdgeId(edgeData, edgeData.source_algorithm)
      }
      return makeStandardEdgeId(edgeData.from, edgeData.to, edgeData.lag)
    },

    buildEdgeRecord(edgeData) {
      const fallbackOldId = edgeData.oldEdgeId || edgeData.id
      const fallbackExperts = (fallbackOldId && this.edgeExpertMap[fallbackOldId]) || edgeData.experts || []
      const fallbackConfidence = fallbackOldId ? this.edgeConfidenceMap[fallbackOldId] : edgeData.confidence
      const edgePayload = { ...edgeData }
      delete edgePayload.oldEdgeId
      delete edgePayload.old_lag
      const record = {
        ...edgePayload,
        id: edgeData.id || this.buildEdgeId(edgeData),
        arrows: edgeData.arrows || 'to',
        label: edgeData.label || `lag ${edgeData.lag}`,
        experts: fallbackExperts,
        confidence: typeof edgeData.confidence === 'number' ? edgeData.confidence : fallbackConfidence
      }
      const fromNode = this.nodesDS?.get(record.from)
      const toNode = this.nodesDS?.get(record.to)
      const enriched = enrichEdgeWithNodeContext(record, fromNode, toNode)
      enriched.title = this.serializeTitle({
        ...enriched,
        title: undefined
      })
      return enriched
    },

    buildCurrentGraphPayload() {
      return buildGraphPayload({
        graphName: this.selectedGraph,
        nodes: this.nodesDS ? this.nodesDS.get() : [],
        edges: this.edgesDS ? this.edgesDS.get() : [],
        graphMeta: this.graphMeta,
        edgeExpertMap: this.edgeExpertMap,
        edgeConfidenceMap: this.edgeConfidenceMap
      })
    },

    applyLoadedGraphPackage(pkg) {
      const nodes = (pkg?.graph?.nodes || []).map(node => this.buildNodeRecord(node.id || node.label, node))
      this.nodesDS = markRaw(new DataSet(nodes))

      this.edgeExpertMap = { ...(pkg?.edge_expert_map || {}) }
      this.edgeConfidenceMap = { ...(pkg?.edge_confidence_map || {}) }

      const edges = (pkg?.graph?.edges || []).map(edge => {
        const prepared = this.buildEdgeRecord(edge)
        if (!(prepared.id in this.edgeExpertMap) && Array.isArray(prepared.experts)) {
          this.edgeExpertMap[prepared.id] = [...prepared.experts]
        }
        if (!(prepared.id in this.edgeConfidenceMap) && typeof prepared.confidence === 'number') {
          this.edgeConfidenceMap[prepared.id] = prepared.confidence
        }
        return prepared
      })
      this.edgesDS = markRaw(new DataSet(edges))

      this.graphMeta = {
        graph_name: pkg?.meta?.graph_name || this.selectedGraph,
        source: pkg?.meta?.source || 'team_a_unknown',
        is_placeholder: !!pkg?.meta?.is_placeholder,
        placeholder_label: pkg?.meta?.placeholder_label || null,
        placeholder_message: pkg?.meta?.placeholder_message || null,
        ...pkg?.meta
      }
      this.selectedGraph = this.graphMeta.graph_name || this.selectedGraph
      this.simulationBridgeMeta = {}
      this.discoveryResultsByAlgorithm = {}
      this.discoveryBridgeMetaByAlgorithm = {}
      this.discoveryJobByAlgorithm = {}
      this.lastDiscoveryResults = null
      this.showResultsAvailable = false
      this.integratedEdgeIds = new Set()
      this.pendingGraphAction = null
      this.selected = { type: null, id: null }
      this.selectedEdgeFrom = ''
      this.selectedEdgeTo = ''
      this.refreshDerivedState(true)
      this.renderNetwork()
    },

    refreshDerivedState(resetLagSelection = false) {
      const edgeList = this.edgesDS ? this.edgesDS.get() : []
      const uniqueLags = Array.from(new Set(edgeList.map(edge => edge.lag))).sort((a, b) => a - b)
      this.lags = [...uniqueLags]

      if (uniqueLags.length > 0) {
        this.minLag = Math.min(...uniqueLags)
        this.maxLag = Math.max(...uniqueLags)
        this.lagRange = [this.minLag, this.maxLag]
      } else {
        this.minLag = 0
        this.maxLag = 0
        this.lagRange = [0, 0]
      }

      if (resetLagSelection || this.lagSelectedSet.length === 0) {
        this.lagSelectedSet = [...uniqueLags]
      } else {
        const nextSelection = this.lagSelectedSet.filter(lag => uniqueLags.includes(lag))
        this.lagSelectedSet = nextSelection.length > 0 ? nextSelection : [...uniqueLags]
      }

      const expertSet = new Set(['Virtual Expert A', 'Virtual Expert B', 'Virtual Expert C'])
      Object.values(this.edgeExpertMap).forEach(experts => {
        if (Array.isArray(experts)) {
          experts.forEach(expert => expertSet.add(expert))
        }
      })
      this.expertOptions = Array.from(expertSet)
      this.selectedExperts = this.selectedExperts.filter(expert => expertSet.has(expert))
      if (this.selectedExperts.length === 0) {
        this.selectedExperts = [...this.expertOptions]
      }

      this.confidenceRange = [0, 1]
      if (this.edgesDS) {
        this.applyLagFilter()
      }
    },

    transferEdgeMetadata(oldEdgeId, newEdgeId) {
      if (!oldEdgeId || oldEdgeId === newEdgeId) return

      if (oldEdgeId in this.edgeExpertMap) {
        this.edgeExpertMap[newEdgeId] = [...this.edgeExpertMap[oldEdgeId]]
        delete this.edgeExpertMap[oldEdgeId]
      }

      if (oldEdgeId in this.edgeConfidenceMap) {
        this.edgeConfidenceMap[newEdgeId] = this.edgeConfidenceMap[oldEdgeId]
        delete this.edgeConfidenceMap[oldEdgeId]
      }

      if (this.integratedEdgeIds.has(oldEdgeId)) {
        this.integratedEdgeIds.delete(oldEdgeId)
        this.integratedEdgeIds.add(newEdgeId)
      }
    },

    clearSelectionState() {
      if (this.network) {
        this.network.unselectAll()
      }
      this.selected = { type: null, id: null }
      this.selectedEdgeFrom = ''
      this.selectedEdgeTo = ''
      this.pendingGraphAction = null
    },

    async createNewGraph() {
      try {
        const suggestedName = `graph-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-')}`
        const { value } = await this.$prompt('Enter a graph name', 'Create New Graph', {
          confirmButtonText: 'Create',
          cancelButtonText: 'Cancel',
          inputValue: suggestedName
        })

        const response = await createGraph(value)
        this.applyLoadedGraphPackage(response.data)
        this.hasUnsavedChanges = false
        this.editMode = true
        this.activePanel = 'editor'
        this.loadDialogVisible = false
        if (!this.availableGraphs.includes(this.selectedGraph)) {
          this.availableGraphs.push(this.selectedGraph)
          this.availableGraphs.sort()
        }
        this.$message.success(`Created graph "${this.selectedGraph}"`)
      } catch (error) {
        if (error !== 'cancel' && error !== 'close') {
          console.error(error)
          this.$message.error('Failed to create graph')
        }
      }
    },

    openLoadDialog() {
      this.loadDialogVisible = true
      listGraphs().then(res => {
        this.availableGraphs = res.data || []
      }).catch(err => {
        console.error('Error fetching graphs:', err)
        this.availableGraphs = []
      })
    },

    loadSelected() {
      loadGraph(this.selectedGraph).then(res => {
        this.applyLoadedGraphPackage(res.data)
        this.hasUnsavedChanges = false
        this.editMode = false
        this.loadDialogVisible = false
        if (this.graphMeta.is_placeholder) {
          this.$message.warning(this.graphMeta.placeholder_message || `Graph "${this.selectedGraph}" loaded with Team A placeholder data`)
        } else {
          this.$message.success(`Graph "${this.selectedGraph}" loaded successfully`)
        }
      }).catch(error => {
        console.error(error)
        this.$message.error('Failed to load graph')
      })
    },

    handleUpload(options) {
      const formData = new FormData()
      formData.append('file', options.file)

      return uploadGraph(formData).then(res => {
        this.selectedGraph = res.data.graph_name
        if (!this.availableGraphs.includes(res.data.graph_name)) {
          this.availableGraphs.push(res.data.graph_name)
          this.availableGraphs.sort()
        }
        if (res.data?.bridge_meta?.is_placeholder) {
          this.$message.warning(res.data.bridge_meta.message)
        } else {
          this.$message.success('Graph uploaded successfully')
        }
        this.loadSelected()
      }).catch(error => {
        console.error(error)
        this.$message.error('Failed to upload graph')
      })
    },

    submitUpload() {
      this.$refs.uploadRef.submit()
    },

    handleExceed() {
      this.$message.warning('Only one file can be uploaded at a time')
    },

    async saveCurrentGraph() {
      if (!this.selectedGraph) {
        this.$message.warning('Create or load a graph first')
        return
      }

      try {
        const response = await saveGraph(this.selectedGraph, this.buildCurrentGraphPayload())
        if (response.data?.graph_payload) {
          this.graphMeta = {
            ...this.graphMeta,
            ...response.data.graph_payload.meta
          }
        }
        this.hasUnsavedChanges = false

        if (response.data?.bridge_meta?.team_b_pending) {
          this.$message.warning(response.data.bridge_meta.message)
        } else {
          this.$message.success(`Saved graph "${this.selectedGraph}"`)
        }
      } catch (error) {
        console.error(error)
        this.$message.error('Failed to save graph')
      }
    },

    addNodePL(nodeData, callback) {
      this.pendingGraphAction = { type: 'node', mode: 'add', callback }
      this.selected = { type: 'node', id: null }
      this.activePanel = 'editor'
      this.$nextTick(() => {
        if (this.$refs.nodeEditor) {
          this.$refs.nodeEditor.setData({ id: '', type: 'continuous' })
          this.$refs.nodeEditor.setEditMode('add')
        }
      })
    },

    addEdgePL(edgeData, callback) {
      if (!edgeData?.from || !edgeData?.to) {
        callback(null)
        return
      }

      this.pendingGraphAction = { type: 'edge', mode: 'add', callback }
      this.selected = { type: 'edge', id: null }
      this.selectedEdgeFrom = edgeData.from
      this.selectedEdgeTo = edgeData.to
      this.activePanel = 'editor'
      this.$nextTick(() => {
        const fromNode = this.nodesDS.get(edgeData.from)
        const toNode = this.nodesDS.get(edgeData.to)
        const prepared = this.buildEdgeRecord({
          ...edgeData,
          lag: 1,
          input_len: 1,
          effect_len: 1
        })
        if (this.$refs.edgeEditor) {
          this.$refs.edgeEditor.setData(fromNode?.type, toNode?.type, prepared)
          this.$refs.edgeEditor.setEditMode('add')
        }
      })
    },

    deleteNodePL(data, callback) {
      const nodeIds = data?.nodes || []
      const removedEdgeIds = this.edgesDS
        ? this.edgesDS.get().filter(edge => nodeIds.includes(edge.from) || nodeIds.includes(edge.to)).map(edge => edge.id)
        : []

      callback(data)

      removedEdgeIds.forEach(edgeId => {
        delete this.edgeExpertMap[edgeId]
        delete this.edgeConfidenceMap[edgeId]
        this.integratedEdgeIds.delete(edgeId)
      })

      this.hasUnsavedChanges = true
      this.refreshDerivedState(true)
      this.clearSelectionState()
    },

    deleteEdgePL(data, callback) {
      const edgeIds = data?.edges || []
      callback(data)
      edgeIds.forEach(edgeId => {
        delete this.edgeExpertMap[edgeId]
        delete this.edgeConfidenceMap[edgeId]
        this.integratedEdgeIds.delete(edgeId)
      })
      this.hasUnsavedChanges = true
      this.refreshDerivedState(true)
      this.clearSelectionState()
    },

    renderNetwork() {
      const container = this.$refs.graphContainer
      if (!container || !this.nodesDS || !this.edgesDS) return

      const options = {
        manipulation: {
          enabled: this.editMode,
          addNode: (nodeData, callback) => this.addNodePL(nodeData, callback),
          addEdge: (edgeData, callback) => this.addEdgePL(edgeData, callback),
          deleteNode: (data, callback) => this.deleteNodePL(data, callback),
          deleteEdge: (data, callback) => this.deleteEdgePL(data, callback),
          editNode: false,
          editEdge: false
        },
        interaction: {
          hover: true,
          tooltipDelay: 100,
          hideEdgesOnDrag: false,
          hideEdgesOnZoom: false
        },
        physics: {
          stabilization: {
            enabled: true,
            iterations: 100
          }
        },
        layout: {
          improvedLayout: false
        },
        nodes: {
          shape: 'dot',
          size: 22,
          font: {
            size: 15,
            face: 'Inter, -apple-system, BlinkMacSystemFont, SF Pro Display, Segoe UI, system-ui, sans-serif',
            color: '#1F2937',
            bold: {
              color: '#F97316',
              size: 17,
              face: 'Inter, -apple-system, BlinkMacSystemFont, SF Pro Display'
            }
          },
          borderWidth: 3,
          borderWidthSelected: 4,
          color: {
            border: '#F97316',
            background: '#FFFFFF',
            highlight: {
              border: '#EA580C',
              background: '#FFF7ED'
            },
            hover: {
              border: '#FB923C',
              background: '#FFEDD5'
            }
          },
          shadow: {
            enabled: true,
            color: 'rgba(249, 115, 22, 0.25)',
            size: 12,
            x: 0,
            y: 4
          },
          shadowSelected: {
            enabled: true,
            color: 'rgba(249, 115, 22, 0.4)',
            size: 14,
            x: 0,
            y: 0
          },
          shapeProperties: {
            borderRadius: 12
          },
          chosen: {
            node(values, id, selected) {
              if (selected) {
                values.borderWidth = 4
                values.shadowSize = 14
                values.shadowColor = 'rgba(249, 115, 22, 0.4)'
                values.size = 22.5
              }
            }
          }
        },
        edges: {
          width: 2,
          selectionWidth: 3.5,
          arrows: {
            to: {
              enabled: true,
              scaleFactor: 0.6,
              type: 'arrow'
            }
          },
          arrowStrikethrough: true,
          font: {
            size: 13,
            face: 'Inter, SF Mono, Monaco, monospace',
            color: '#6B7280',
            strokeWidth: 3,
            strokeColor: '#FFFFFF',
            align: 'middle',
            bold: {
              size: 14,
              face: 'Inter',
              color: '#1F2937'
            }
          },
          shadow: {
            enabled: true,
            color: 'rgba(0, 0, 0, 0.12)',
            size: 8,
            x: 0,
            y: 2
          },
          hoverWidth: 2.5,
          chosen: {
            edge(values, id, selected, hovering) {
              if (hovering) {
                values.width = 2.5
                values.shadow = true
                values.shadowSize = 12
                values.shadowX = 0
                values.shadowY = 3
              }
              if (selected) {
                values.width = 3.5
                values.shadow = true
                values.shadowSize = 16
                values.shadowColor = 'rgba(14, 165, 233, 0.45)'
                values.shadowX = 0
                values.shadowY = 0
              }
            }
          }
        }
      }

      const filter = this.getEdgeFilter()
      this.edgesView = markRaw(new DataView(this.edgesDS, { filter }))

      if (!this.network) {
        this.network = markRaw(new Network(container, { nodes: this.nodesDS, edges: this.edgesView }, options))
        this.network.once('stabilizationIterationsDone', () => {
          this.network.setOptions({ physics: false })
        })

        this.network.on('select', params => {
          if (params.nodes.length > 0) {
            this.handleNodeSelection(params.nodes[0])
          } else if (params.edges.length > 0) {
            this.handleEdgeSelection(params.edges[0])
          } else {
            this.selected = { type: null, id: null }
          }
        })
      } else {
        this.network.setData({ nodes: this.nodesDS, edges: this.edgesView })
        this.network.setOptions(options)
      }
    },

    handleNodeSelection(nodeId) {
      if (!nodeId || !this.nodesDS) return
      this.selected = { type: 'node', id: nodeId }
      this.activePanel = 'editor'
      this.$nextTick(() => {
        if (this.network) {
          const selectedNodeIds = this.network.getSelectedNodes()
          if (selectedNodeIds.length !== 1 || selectedNodeIds[0] !== nodeId) {
            this.network.selectNodes([nodeId])
          }
        }
        const nodeData = this.nodesDS.get(nodeId)
        if (this.$refs.nodeEditor) {
          this.$refs.nodeEditor.setData(nodeData)
          this.$refs.nodeEditor.setEditMode('edit')
        }
      })
    },

    handleEdgeSelection(edgeId) {
      if (!edgeId || !this.edgesDS) return
      this.selected = { type: 'edge', id: edgeId }
      this.activePanel = 'editor'
      this.$nextTick(() => {
        if (this.network) {
          const selectedEdgeIds = this.network.getSelectedEdges()
          if (selectedEdgeIds.length !== 1 || selectedEdgeIds[0] !== edgeId) {
            this.network.selectEdges([edgeId])
          }
        }
        const edgeData = this.edgesDS.get(edgeId)
        if (edgeData && this.$refs.edgeEditor) {
          const fromNode = this.nodesDS.get(edgeData.from)
          const toNode = this.nodesDS.get(edgeData.to)
          const prepared = enrichEdgeWithNodeContext(edgeData, fromNode, toNode)
          this.selectedEdgeFrom = edgeData.from
          this.selectedEdgeTo = edgeData.to
          this.$refs.edgeEditor.setData(fromNode?.type, toNode?.type, prepared)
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
      if (!this.nodesDS) return

      const { edit_type, data } = payload
      const nodeId = data.nodeName
      const oldNodeName = data.oldNodeName || this.selected.id
      const record = this.buildNodeRecord(nodeId, data.attr)
      const selectedNodeId = nodeId

      if (edit_type === 'add') {
        if (this.nodesDS.get(nodeId)) {
          this.$message.error(`Node "${nodeId}" already exists`)
          return
        }

        if (this.pendingGraphAction?.callback) {
          this.pendingGraphAction.callback(record)
        } else {
          this.nodesDS.add(record)
        }
        this.pendingGraphAction = null

        this.$message.success(`Node "${nodeId}" added successfully`)
      } else if (edit_type === 'edit') {
        if (oldNodeName !== nodeId && this.nodesDS.get(nodeId)) {
          this.$message.error(`Node "${nodeId}" already exists`)
          return
        }

        if (oldNodeName && oldNodeName !== nodeId) {
          const connectedEdges = this.edgesDS.get().filter(edge => edge.from === oldNodeName || edge.to === oldNodeName)
          this.nodesDS.remove(oldNodeName)
          this.nodesDS.add(record)

          connectedEdges.forEach(edge => {
            const updatedEdge = {
              ...edge,
              from: edge.from === oldNodeName ? nodeId : edge.from,
              to: edge.to === oldNodeName ? nodeId : edge.to,
              id: edge.source_algorithm ? this.buildAlgorithmEdgeId({
                ...edge,
                from: edge.from === oldNodeName ? nodeId : edge.from,
                to: edge.to === oldNodeName ? nodeId : edge.to
              }, edge.source_algorithm) : makeStandardEdgeId(
                edge.from === oldNodeName ? nodeId : edge.from,
                edge.to === oldNodeName ? nodeId : edge.to,
                edge.lag
              )
            }
            const nextEdge = this.buildEdgeRecord(updatedEdge)
            this.transferEdgeMetadata(edge.id, nextEdge.id)
            if (edge.id !== nextEdge.id) {
              this.edgesDS.remove(edge.id)
              this.edgesDS.add(nextEdge)
            } else {
              this.edgesDS.update(nextEdge)
            }
          })
        } else {
          this.nodesDS.update(record)
          this.edgesDS.get().forEach(edge => {
            if (edge.from === nodeId || edge.to === nodeId) {
              this.edgesDS.update(this.buildEdgeRecord(edge))
            }
          })
        }

        this.$message.success(`Node "${nodeId}" updated successfully`)
      }

      this.hasUnsavedChanges = true
      this.refreshDerivedState(true)
      this.handleNodeSelection(selectedNodeId)
    },

    handleCancelNode() {
      if (this.pendingGraphAction?.callback) {
        this.pendingGraphAction.callback(null)
      }
      this.clearSelectionState()
    },

    handleSaveEdge(payload) {
      if (!this.edgesDS) return

      const { edit_type, data } = payload
      const record = this.buildEdgeRecord(data)
      const oldEdgeId = data.oldEdgeId || this.selected.id
      const selectedEdgeId = record.id

      if (edit_type === 'add') {
        if (this.edgesDS.get(record.id)) {
          this.$message.error(`Edge "${record.from} → ${record.to}" with lag ${record.lag} already exists`)
          return
        }

        if (this.pendingGraphAction?.callback) {
          this.pendingGraphAction.callback(record)
        } else {
          this.edgesDS.add(record)
        }
        this.pendingGraphAction = null
        this.$message.success(`Edge "${record.from} → ${record.to}" added successfully`)
      } else if (edit_type === 'edit') {
        if (oldEdgeId !== record.id && this.edgesDS.get(record.id)) {
          this.$message.error(`Edge "${record.from} → ${record.to}" with lag ${record.lag} already exists`)
          return
        }

        this.transferEdgeMetadata(oldEdgeId, record.id)
        if (oldEdgeId && oldEdgeId !== record.id) {
          this.edgesDS.remove(oldEdgeId)
          this.edgesDS.add(record)
        } else {
          this.edgesDS.update(record)
        }
        this.$message.success(`Edge "${record.from} → ${record.to}" updated successfully`)
      }

      if (Array.isArray(record.experts) && record.experts.length > 0) {
        this.edgeExpertMap[record.id] = [...record.experts]
      }
      if (typeof record.confidence === 'number') {
        this.edgeConfidenceMap[record.id] = record.confidence
      }

      this.hasUnsavedChanges = true
      this.refreshDerivedState(true)
      this.handleEdgeSelection(selectedEdgeId)
    },

    handleCancelEdge() {
      if (this.pendingGraphAction?.callback) {
        this.pendingGraphAction.callback(null)
      }
      this.clearSelectionState()
    },

    unique(arr) { return Array.from(new Set(arr)) },

    getEdgeFilter() {
      const mode = this.filterMode
      const range = [...this.lagRange]
      const useBoxes = this.useLagCheckboxes
      const selectedLags = new Set(this.lagSelectedSet)
      const selectedExperts = new Set(this.selectedExperts)
      const expertMap = this.edgeExpertMap
      const confMap = this.edgeConfidenceMap
      const confRange = [...this.confidenceRange]
      if (mode === 'lag') {
        if (useBoxes) {
          return edge => selectedLags.has(edge.lag)
        }
        return edge => edge.lag >= range[0] && edge.lag <= range[1]
      }
      if (mode === 'expert') {
        return edge => {
          const id = edge.id || `${edge.from}_${edge.to}_${edge.lag}`
          const experts = expertMap[id] || []
          return experts.some(expert => selectedExperts.has(expert))
        }
      }
      if (mode === 'confidence') {
        return edge => {
          const id = edge.id || `${edge.from}_${edge.to}_${edge.lag}`
          const confidence = confMap[id]
          if (typeof confidence !== 'number') return true
          return confidence >= confRange[0] && confidence <= confRange[1]
        }
      }
      return () => true
    },

    applyLagFilter() {
      if (!this.edgesDS) return
      const newFilter = this.getEdgeFilter()
      if (this.edgesView && typeof this.edgesView.setOptions === 'function') {
        this.edgesView.setOptions({ filter: newFilter })
        this.edgesView.refresh()
      } else {
        this.edgesView = markRaw(new DataView(this.edgesDS, { filter: newFilter }))
        if (this.network) {
          this.network.setData({ nodes: this.nodesDS, edges: this.edgesView })
        }
      }
    },

    simulate() {
      if (!this.selectedGraph) {
        this.$message.warning('Load a graph first')
        return
      }

      simulateGraph(this.simLength, this.buildCurrentGraphPayload())
        .then(res => {
          const data = res.data
          this.simulationBridgeMeta = data.bridge_meta || {}
          
          // Modern 2025 color palette (soft pastels)
          const traceColors = [
            '#0EA5E9', // Sky blue
            '#10B981', // Emerald
            '#8B5CF6', // Violet
            '#F59E0B', // Amber
            '#EF4444', // Rose
            '#06B6D4', // Cyan
            '#14B8A6', // Teal
            '#A855F7', // Purple
            '#F97316', // Orange
            '#EC4899'  // Pink
          ]
          
          // Override trace styles with modern 2025 aesthetic
          const customData = data.data.map((trace, index) => ({
            ...trace,
            line: {
              color: traceColors[index % traceColors.length],
              width: 2.5,
              shape: 'spline', // Smooth bezier curves
              smoothing: 1.3
            },
            mode: 'lines',
            hoverinfo: 'x+y+name',
            hovertemplate: '<b>%{fullData.name}</b><br>' +
                          'Time: %{x}<br>' +
                          'Value: %{y:.3f}<extra></extra>'
          }))
          
          // Override layout with 2025 modern theme
          const customLayout = {
            ...data.layout,
            // Typography - Inter font family
            font: {
              family: 'Inter, -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif',
              size: 12,
              color: '#1F2937'
            },
            // Background colors - soft whites
            plot_bgcolor: '#FFFFFF',
            paper_bgcolor: '#F9FAFB',
            // Grid and axes - subtle and modern
            xaxis: {
              ...data.layout.xaxis,
              gridcolor: '#E5E7EB',
              gridwidth: 1,
              zeroline: false,
              linecolor: '#D1D5DB',
              linewidth: 1,
              title: {
                ...data.layout.xaxis?.title,
                font: {
                  family: 'Inter, -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif',
                  size: 13,
                  color: '#4B5563'
                }
              }
            },
            // Update all yaxes with modern styling
            ...Object.keys(data.layout).filter(key => key.startsWith('yaxis')).reduce((acc, key) => {
              acc[key] = {
                ...data.layout[key],
                gridcolor: '#E5E7EB',
                gridwidth: 1,
                zeroline: false,
                linecolor: '#D1D5DB',
                linewidth: 1,
                title: {
                  ...data.layout[key]?.title,
                  font: {
                    family: 'Inter, -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif',
                    size: 13,
                    color: '#4B5563'
                  }
                }
              }
              return acc
            }, {}),
            // Margins - clean spacing (reduced bottom to minimize padding)
            margin: {
              l: 60,
              r: 20,
              t: 20,
              b: 30,
              pad: 4
            },
            // Hover - modern tooltip
            hovermode: 'x unified',
            hoverlabel: {
              bgcolor: 'rgba(255, 255, 255, 0.95)',
              bordercolor: '#E5E7EB',
              borderwidth: 1,
              font: {
                family: 'Inter, -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif',
                size: 12,
                color: '#1F2937'
              },
              namelength: -1
            },
            // Legend - modern styling
            legend: {
              bgcolor: 'rgba(255, 255, 255, 0.8)',
              bordercolor: '#E5E7EB',
              borderwidth: 1,
              font: {
                family: 'Inter, -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif',
                size: 11,
                color: '#4B5563'
              },
              x: 1.02,
              y: 1,
              xanchor: 'left',
              yanchor: 'top',
              itemclick: 'toggleothers',
              itemdoubleclick: false
            },
            // Remove default annotations/titles if they exist
            title: {
              ...(data.layout.title || {}),
              font: {
                family: 'Inter, -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif',
                size: 16,
                color: '#1F2937'
              }
            },
            // Autosize
            autosize: true
          }
          
          // Render with custom styling
          Plotly.newPlot(
            this.$refs.plotContainer, 
            customData, 
            customLayout, 
            {
              responsive: true,
              displayModeBar: true,
              modeBarButtonsToRemove: ['pan2d', 'lasso2d'],
              displaylogo: false,
              toImageButtonOptions: {
                format: 'png',
                filename: 'simulation',
                height: 600,
                width: 1200,
                scale: 2
              }
            }
          )
          
          if (this.simulationBridgeMeta.is_placeholder) {
            this.$message.warning(this.simulationBridgeMeta.message || 'Simulation completed with Team A placeholder data')
          } else {
            this.$message.success('Simulation completed successfully')
          }
          this.simulationCompleted = true
        })
        .catch(error => {
          console.error(error)
          this.$message.error('Simulation failed')
        })
    },

    buildAlgorithmEdgeId(edge, algo) {
      const algorithm = algo || (this.lastDiscoveryResults && this.lastDiscoveryResults.algorithm) || this.selectedAlgorithm || 'Algorithm'
      return `${edge.from}-${edge.to}-${edge.lag}-${algorithm}`
    },

    async runCausalDiscovery() {
      if (!this.selectedGraph) {
        this.$message.warning('Load a graph first')
        return
      }
      if (!this.selectedAlgorithm) {
        this.$message.warning('Please select an algorithm')
        return
      }
      this.isDiscoveryRunning = true
      try {
        const runResponse = await runDiscovery(this.selectedAlgorithm, this.buildCurrentGraphPayload(), this.selectedGraph)
        const jobId = runResponse.data?.job_id
        const resultsResponse = await getDiscoveryResults(jobId)
        const results = resultsResponse.data
        if (!results || !Array.isArray(results.edges)) {
          this.$message.error('No results found for algorithm')
          this.isDiscoveryRunning = false
          return
        }
        this.lastDiscoveryResults = results
        this.showResultsAvailable = true
        const algo = results.algorithm || this.selectedAlgorithm || 'Algorithm'
        this.discoveryJobByAlgorithm[algo] = jobId
        this.discoveryBridgeMetaByAlgorithm[algo] = results.bridge_meta || runResponse.data?.bridge_meta || {}
        // Initialize tracking: check which edges are already integrated
        if (this.edgesDS && Array.isArray(results.edges)) {
          // Persist results per algorithm for accordion
          this.discoveryResultsByAlgorithm[algo] = results
          results.edges.forEach(e => {
            const id = this.buildAlgorithmEdgeId(e, algo)
            if (this.edgesDS.get(id)) {
              this.integratedEdgeIds.add(id)
            }
          })
        }
        // Auto-expand if only one algorithm exists so far
        const algos = Object.keys(this.discoveryResultsByAlgorithm)
        if (algos.length === 1) this.activeAlgoAccordion = algos[0]
        if (this.discoveryBridgeMetaByAlgorithm[algo]?.is_placeholder) {
          this.$message.warning(this.discoveryBridgeMetaByAlgorithm[algo].message || `Loaded placeholder ${algo} discovery results`)
        } else {
          this.$message.success(`Discovery completed: ${results.edges.length} suggestions from ${this.selectedAlgorithm}`)
        }
      } catch (e) {
        console.error(e)
        this.$message.error('Failed to run discovery')
      } finally {
        this.isDiscoveryRunning = false
      }
    },

    goToResults() {
      this.activePanel = 'comparison'
      // If only one algorithm, expand it
      const algos = Object.keys(this.discoveryResultsByAlgorithm)
      if (algos.length === 1) this.activeAlgoAccordion = algos[0]
    },

    integrateDiscoveredEdge(edge, algoParam) {
      if (!this.edgesDS || !edge) {
        this.$message.warning('Load a graph first')
        return
      }
      const algo = algoParam || (this.lastDiscoveryResults && this.lastDiscoveryResults.algorithm) || this.selectedAlgorithm || 'Algorithm'
      if (!this.expertOptions.includes(algo)) this.expertOptions.push(algo)
      if (!this.selectedExperts.includes(algo)) this.selectedExperts.push(algo)
      const id = this.buildAlgorithmEdgeId(edge, algo)
      this.edgesDS.add(this.buildEdgeRecord({
        id,
        from: edge.from,
        to: edge.to,
        lag: edge.lag,
        weight: edge.weight,
        confidence: edge.confidence,
        experts: [ ...(this.edgeExpertMap[id] || []), algo ],
        source_algorithm: algo,
        placeholder_origin: edge.placeholder_origin || null
      }))
      this.edgeExpertMap[id] = [ ...(this.edgeExpertMap[id] || []), algo ]
      if (typeof edge.confidence === 'number') this.edgeConfidenceMap[id] = edge.confidence
      this.integratedEdgeIds.add(id) // Track as integrated
      this.hasUnsavedChanges = true
      this.refreshDerivedState(true)
      this.$message.success(`Integrated ${edge.from} → ${edge.to} (lag ${edge.lag}) from ${algo}`)
    },

    removeIntegratedEdge(edge, algoParam) {
      if (!this.edgesDS || !edge) return
      const algo = algoParam || (this.lastDiscoveryResults && this.lastDiscoveryResults.algorithm) || this.selectedAlgorithm || 'Algorithm'
      const id = this.buildAlgorithmEdgeId(edge, algo)
      try {
        this.edgesDS.remove(id)
        this.integratedEdgeIds.delete(id) // Remove from tracking
        delete this.edgeExpertMap[id]
        delete this.edgeConfidenceMap[id]
        this.hasUnsavedChanges = true
        this.refreshDerivedState(true)
        this.$message.success(`Removed ${edge.from} → ${edge.to} (lag ${edge.lag}) from view`)
      } catch (e) {
        this.integratedEdgeIds.delete(id) // Clean up tracking even if removal fails
        this.$message.warning('Edge was not integrated')
      }
    },

    isEdgeIntegrated(edge, algoParam) {
      if (!edge) return false
      const algo = algoParam || (this.lastDiscoveryResults && this.lastDiscoveryResults.algorithm) || this.selectedAlgorithm || 'Algorithm'
      const id = this.buildAlgorithmEdgeId(edge, algo)
      return this.integratedEdgeIds.has(id)
    },

    addDiscoveredEdgesToGraph(results) {
      if (!this.edgesDS) {
        this.$message.warning('Load a graph first')
        return
      }
      const algo = results.algorithm || this.selectedAlgorithm
      // ensure expert option exists and is selected
      if (!this.expertOptions.includes(algo)) {
        this.expertOptions.push(algo)
      }
      if (!this.selectedExperts.includes(algo)) {
        this.selectedExperts.push(algo)
      }
      const toAdd = []
      results.edges.forEach(e => {
        if (typeof e.confidence === 'number' && e.confidence < this.minDiscoveryConfidence) return
        const id = `${e.from}-${e.to}-${e.lag}-${algo}`
        toAdd.push(this.buildEdgeRecord({
          id,
          from: e.from,
          to: e.to,
          lag: e.lag,
          weight: e.weight,
          confidence: e.confidence,
          experts: [ ...(this.edgeExpertMap[id] || []), algo ],
          source_algorithm: algo,
          placeholder_origin: e.placeholder_origin || null
        }))
        // tag edge with algorithm as expert
        this.edgeExpertMap[id] = [ ...(this.edgeExpertMap[id] || []), algo ]
        this.edgeConfidenceMap[id] = typeof e.confidence === 'number' ? e.confidence : this.edgeConfidenceMap[id]
      })
      if (toAdd.length > 0) {
        this.edgesDS.add(toAdd)
        this.hasUnsavedChanges = true
        this.refreshDerivedState(true)
      }
    },

    // Algorithm Comparison handlers
    handleAcceptEdge(edge) {
      if (!this.edgesDS) {
        this.$message.warning('Load a graph first')
        return
      }
      
      const newEdge = this.buildEdgeRecord({
        id: `${edge.from}-${edge.to}-${edge.lag}`,
        from: edge.from,
        to: edge.to,
        lag: edge.lag,
        weight: edge.weight,
        confidence: edge.confidence
      })
      
      this.edgesDS.add(newEdge)
      this.hasUnsavedChanges = true
      this.refreshDerivedState(true)
      this.$message.success(`Added edge: ${edge.from} → ${edge.to} (lag ${edge.lag})`)
    },

    handleUpdateEdgeLag(payload) {
      if (!this.edgesDS) {
        this.$message.warning('Load a graph first')
        return
      }
      
      const { from, to, lag, newLag } = payload
      const existingEdge = this.edgesDS.get().find(edge => edge.from === from && edge.to === to && edge.lag === lag)
      
      if (existingEdge) {
        const updatedEdge = this.buildEdgeRecord({
          ...existingEdge,
          lag: newLag
        })
        this.transferEdgeMetadata(existingEdge.id, updatedEdge.id)
        if (existingEdge.id !== updatedEdge.id) {
          this.edgesDS.remove(existingEdge.id)
          this.edgesDS.add(updatedEdge)
        } else {
          this.edgesDS.update(updatedEdge)
        }
        this.hasUnsavedChanges = true
        this.refreshDerivedState(true)
        this.$message.success(`Updated lag for ${from} → ${to} from ${lag} to ${newLag}`)
      }
    },
  },
  mounted() {
    // Initialize theme system
    const { initTheme } = useTheme()
    initTheme()
  },
  watch: {
    editMode() {
      if (this.network && this.nodesDS && this.edgesDS) {
        this.renderNetwork()
      }
    }
  }
}
</script>

<style scoped>
/* 2025 Modern Design System */
* {
  box-sizing: border-box;
}

#app {
  /* Modern gradient background - uses theme variable */
  background: var(--theme-bg-gradient, linear-gradient(135deg, #F9FAFB 0%, #F3F4F6 100%));
  height: 100vh;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
  font-size: 14px;
  font-weight: 400;
  color: var(--theme-text-primary, #1F2937);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  letter-spacing: -0.011em;
}

/* Dashboard Header - Glassmorphism */
.dashboard-header {
  height: 56px;
  background: linear-gradient(135deg, var(--theme-header-from, rgba(14, 165, 233, 0.95)) 0%, var(--theme-header-to, rgba(2, 132, 199, 0.95)) 100%);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 40px;
  box-shadow: 0 4px 24px var(--theme-header-shadow, rgba(14, 165, 233, 0.15)), 
              0 1px 0 rgba(255, 255, 255, 0.1) inset;
  position: sticky;
  top: 0;
  z-index: 1000;
  border-bottom: 1px solid rgba(255, 255, 255, 0.15);
}

.user-avatar {
  background-color: var(--theme-primary, #F97316) !important;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.logo-container {
  display: flex;
  align-items: center;
  gap: 14px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.logo-container:hover {
  transform: scale(1.05) translateY(-1px);
  filter: drop-shadow(0 4px 12px rgba(255, 255, 255, 0.25));
}

.logo-icon {
  font-size: 36px;
  color: white;
  filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.2));
  transition: all 0.3s ease;
}

.logo-container:hover .logo-icon {
  transform: rotate(-5deg);
}

.logo-text {
  font-size: 26px;
  font-weight: 700;
  color: white;
  letter-spacing: -0.8px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.header-subtitle {
  color: rgba(255, 255, 255, 0.95);
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.4px;
  text-transform: uppercase;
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
  min-height: 0;
  overflow: hidden;
}

/* Sidebar - Modern Card Style */
.sidebar {
  width: 280px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: 4px 0 24px rgba(0, 0, 0, 0.04),
              1px 0 0 rgba(0, 0, 0, 0.02);
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  padding: 28px 0;
  position: relative;
  z-index: 100;
  border-right: 1px solid rgba(226, 232, 240, 0.6);
  flex-shrink: 0;
  overflow: visible;
}

.sidebar.collapsed {
  width: 80px;
}

.collapse-btn {
  position: absolute;
  right: -18px;
  top: 24px;
  z-index: 10;
  background: white;
  border: 2px solid #E5E7EB !important;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08),
              0 0 0 1px rgba(0, 0, 0, 0.02) !important;
  border-radius: 50% !important;
  transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.collapse-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 16px rgba(249, 115, 22, 0.15),
              0 0 0 2px rgba(249, 115, 22, 0.1) !important;
  border-color: #F97316 !important;
}

.sidebar-menu {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 0 20px;
  margin-top: 24px;
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  min-height: 0;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px 16px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  color: #4B5563;
  font-weight: 500;
  font-size: 15px;
  letter-spacing: -0.2px;
  position: relative;
  overflow: hidden;
  border: 1px solid transparent;
  background: #FFFFFF;
}

.menu-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 0;
  background: linear-gradient(90deg, rgba(249, 115, 22, 0.1) 0%, transparent 100%);
  transition: width 0.3s ease;
}

.menu-item:hover {
  background: #F7FAFC;
  color: #F97316;
  border-color: #E5E7EB;
}

.menu-item:hover::before {
  width: 100%;
}

.menu-item.active {
  background: var(--theme-sidebar-active, #FFF7ED);
  color: var(--theme-sidebar-active-text, #C2410C);
  border-color: var(--theme-sidebar-active-border, #FDBA74);
  font-weight: 700;
}

.menu-item.active::before {
  display: none;
}

.menu-icon {
  font-size: 22px;
  flex-shrink: 0;
  transition: transform 0.3s ease;
}

.menu-item:hover .menu-icon {
  transform: scale(1.1);
}

.menu-item.active .menu-icon {
  color: #C2410C;
}

.menu-text {
  white-space: nowrap;
}

/* Collapsed sidebar adjustments */
.sidebar.collapsed .menu-item {
  justify-content: center;
  padding: 12px;
  min-width: 48px;
}

.sidebar.collapsed .menu-item.active {
  background: var(--theme-sidebar-active, #FFEDD5);
  border: 2px solid var(--theme-sidebar-active-text, #C2410C);
  border-radius: 8px;
}

.sidebar.collapsed .menu-item.active .menu-icon {
  color: var(--theme-sidebar-active-text, #C2410C);
}


/* Main Content: 2-row layout */
.main-content {
  display: flex; 
  flex-direction: column; 
  flex: 1;
  gap: 0;
  padding: 20px;
  min-width: 0;
  min-height: 0;
  overflow: hidden;
}

/* Top Row: Graph + Filters */
.top-row {
  display: flex;
  gap: 20px;
  flex: 1 1 0;
  min-height: 0;
  overflow: hidden;
  position: relative;
  z-index: 1;
  margin-bottom: 0;
}

/* Graph Section (Left side of top row) - ELEVATED PRIMARY AREA */
.graph-section {
  flex: 1 1 65%;
  display: flex; 
  flex-direction: column; 
  background: white;
  border-radius: 16px; 
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06),
              0 2px 8px rgba(0, 0, 0, 0.03),
              0 0 0 1px rgba(0, 0, 0, 0.02);
  overflow: hidden;
  position: relative;
  transform: translateZ(0);
  transition: all 0.3s ease;
  min-width: 500px;
  max-width: 100%;
}

.graph-section:hover {
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.12),
              0 4px 16px rgba(0, 0, 0, 0.06),
              0 0 0 1px rgba(14, 165, 233, 0.1);
  transform: translateY(-2px) scale(1.002);
}

.section-header {
  display: flex; 
  justify-content: space-between;
  align-items: center; 
  padding: 10px 20px;
  min-height: 44px;
  border-bottom: none;
  background: linear-gradient(135deg, var(--theme-panel-from, #FB923C) 0%, var(--theme-panel-to, #F97316) 100%);
  flex-shrink: 0;
  position: relative;
  overflow: hidden;
}

.section-header::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, 
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.4) 50%,
    rgba(255, 255, 255, 0) 100%);
}

.header-left-section {
  display: flex; 
  align-items: center; 
  gap: 14px;
}

.section-title { 
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  font-weight: 600; 
  color: white;
  margin: 0;
  letter-spacing: -0.2px;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.graph-wrapper { 
  flex: 1;
  padding: 20px;
  overflow: hidden;
  min-height: 0;
  position: relative;
  display: flex;
  flex-direction: column;
}

.graph-container { 
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #FAFBFC 0%, #F9FAFB 100%);
  border-radius: 16px;
  border: 2px solid rgba(226, 232, 240, 0.6);
  min-height: 0;
  max-height: 100%;
  box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.02);
  transition: all 0.3s ease;
}

.graph-container:hover {
  border-color: rgba(14, 165, 233, 0.3);
  box-shadow: inset 0 2px 8px rgba(14, 165, 233, 0.05);
}

/* Resize Handles */
.resize-handle {
  background: transparent;
  transition: background 0.2s ease;
  z-index: 1000;
  position: relative;
  user-select: none;
  -webkit-user-select: none;
  pointer-events: auto;
}

.resize-handle-horizontal {
  width: 4px;
  cursor: col-resize;
  margin: 0 -2px;
}

.resize-handle-horizontal:hover,
.resize-handle-horizontal.resizing {
  background: var(--theme-primary, #F97316);
}

.resize-handle-vertical {
  height: 12px;
  cursor: row-resize;
  margin: 4px 0;
  width: 100%;
  flex-shrink: 0;
  position: relative;
  z-index: 1001;
  background: transparent;
  pointer-events: auto !important;
}

.resize-handle-vertical:hover,
.resize-handle-vertical.resizing {
  background: var(--theme-primary, #F97316);
}

/* Filters Section (Right side of top row, Pinned) - LIGHTER WEIGHT */
.filters-section {
  flex: 0 0 auto;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 16px;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.05),
              0 0 0 1px rgba(0, 0, 0, 0.02);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-width: 200px;
  max-width: 600px;
}

/* Bottom Row: Dynamic Panel (Full Width) */
.bottom-row {
  flex: 0 0 40%;
  min-height: 300px;
  max-height: 70%;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 1;
  margin-top: 0;
}

/* Filters Header - Subtle, Less Important */
.filters-header {
  padding: 10px 20px;
  min-height: 44px;
  border-bottom: 1px solid #E5E7EB;
  background: transparent;
}

.filters-title {
  display: flex; 
  align-items: center; 
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #6B7280;
  margin: 0;
  letter-spacing: 0.3px;
  text-transform: uppercase;
}

.filters-title .el-icon {
  font-size: 18px;
  color: #9CA3AF;
}

.section-header-compact {
  padding: 10px 20px;
  border-bottom: none;
  background: linear-gradient(135deg, var(--theme-panel-from, #FB7185) 0%, var(--theme-panel-to, #F43F5E) 100%);
  position: relative;
  overflow: hidden;
}

.section-header-compact::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, 
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.3) 50%,
    rgba(255, 255, 255, 0) 100%);
}

.section-title-compact {
  display: flex; 
  align-items: center; 
  gap: 10px;
  font-size: 15px;
  font-weight: 600;
  color: white;
  margin: 0;
  letter-spacing: -0.2px;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

.filters-content {
  flex: 1;
  padding: 20px;
  overflow: hidden;
  min-height: 0;
}

/* Single column checkbox groups */
.single-col :deep(.el-checkbox-group) {
  display: flex;
  flex-direction: column;
  gap: 6px;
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
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06),
              0 2px 8px rgba(0, 0, 0, 0.03),
              0 0 0 1px rgba(0, 0, 0, 0.02);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
}

.dynamic-panel:hover {
  box-shadow: 0 12px 48px rgba(0, 0, 0, 0.08),
              0 4px 12px rgba(0, 0, 0, 0.05),
              0 0 0 1px rgba(14, 165, 233, 0.08);
}

.panel-content {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
  overflow: hidden;
}

.panel-header {
  padding: 10px 20px;
  min-height: 44px;
  border-bottom: none;
  background: linear-gradient(135deg, var(--theme-panel-from, #FB923C) 0%, var(--theme-panel-to, #F97316) 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
  position: relative;
  overflow: hidden;
}

.panel-header::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, 
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.3) 50%,
    rgba(255, 255, 255, 0) 100%);
}

.panel-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  font-weight: 600;
  color: white;
  margin: 0;
  letter-spacing: -0.3px;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

.panel-title .el-icon {
  font-size: 18px;
  width: 18px;
  height: 18px;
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
  padding: 20px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.editor-panel-slot {
  flex: 1;
  min-height: 0;
  height: 100%;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* .selected-info removed */

.empty-state-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}

.plot-container-panel {
  width: 100%;
  height: 100%;
  min-height: 300px;
  max-height: 100%;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  overflow: hidden;
  position: relative;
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
  gap: 16px;
  padding: 16px;
  background: linear-gradient(135deg, #FFFFFF 0%, #F9FAFB 100%);
  border-radius: 12px; 
  border: 1px solid rgba(226, 232, 240, 0.8);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.04);
}

.stat-card-compact:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
  border-color: rgba(14, 165, 233, 0.3);
}

.stat-icon-compact {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  display: flex; 
  align-items: center; 
  justify-content: center;
  color: white;
  font-size: 26px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2),
              0 0 0 1px rgba(255, 255, 255, 0.1) inset;
  flex-shrink: 0;
  transition: all 0.3s ease;
}

.stat-card-compact:hover .stat-icon-compact {
  transform: scale(1.05);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.25),
              0 0 0 1px rgba(255, 255, 255, 0.15) inset;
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
   BUTTON STYLES - 2025 Modern Design System
   ======================================== */

/* Default Buttons */
:deep(.el-button) {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
  font-size: 14px;
  font-weight: 500;
  border-radius: 10px;
  padding: 10px 18px;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  letter-spacing: -0.1px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(0, 0, 0, 0.08);
}

:deep(.el-button:hover) {
  transform: translateY(-1px);
}

:deep(.el-button:active) {
  transform: translateY(0);
}

:deep(.el-button--small) {
  font-size: 13px;
  padding: 8px 14px;
  border-radius: 8px;
}

:deep(.el-button--large) {
  font-size: 15px;
  padding: 12px 24px;
  border-radius: 12px;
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

/* Primary Button (Modern Orange with Glow) */
:deep(.el-button--primary) {
  background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
  border: none;
  color: white;
  box-shadow: 0 4px 12px rgba(249, 115, 22, 0.25),
              0 0 0 1px rgba(249, 115, 22, 0.1);
  font-weight: 600;
}

:deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #FB923C 0%, #F97316 100%);
  box-shadow: 0 8px 20px rgba(249, 115, 22, 0.35),
              0 0 20px rgba(249, 115, 22, 0.2);
  transform: translateY(-2px);
}

:deep(.el-button--primary:active) {
  background: linear-gradient(135deg, var(--theme-primary-dark, #EA580C) 0%, var(--theme-primary-dark, #C2410C) 100%);
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(249, 115, 22, 0.2);
}

:deep(.el-button--primary.is-disabled) {
  background: #D1D8DD;
  color: #9BA6B0;
  box-shadow: none;
}

/* Success Button (Modern Emerald) */
:deep(.el-button--success) {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  border: none;
  color: white;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25),
              0 0 0 1px rgba(16, 185, 129, 0.1);
  font-weight: 600;
}

:deep(.el-button--success:hover) {
  background: linear-gradient(135deg, #34D399 0%, #10B981 100%);
  box-shadow: 0 8px 20px rgba(16, 185, 129, 0.35),
              0 0 20px rgba(16, 185, 129, 0.15);
  transform: translateY(-2px);
}

:deep(.el-button--success:active) {
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.2);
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

/* Info Button (Modern Teal) */
:deep(.el-button--info) {
  background: linear-gradient(135deg, #14B8A6 0%, #0D9488 100%);
  border: none;
  color: white;
  box-shadow: 0 4px 12px rgba(20, 184, 166, 0.25),
              0 0 0 1px rgba(20, 184, 166, 0.1);
  font-weight: 600;
}

:deep(.el-button--info:hover) {
  background: linear-gradient(135deg, #5EEAD4 0%, #14B8A6 100%);
  box-shadow: 0 8px 20px rgba(20, 184, 166, 0.35),
              0 0 20px rgba(20, 184, 166, 0.15);
  transform: translateY(-2px);
}

:deep(.el-button--info:active) {
  background: linear-gradient(135deg, #0D9488 0%, #0F766E 100%);
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(20, 184, 166, 0.2);
}

/* Text Buttons */
:deep(.el-button--text) {
  color: #F97316;
  padding: 8px 14px;
  border: none;
  background: transparent;
  font-weight: 500;
}

:deep(.el-button--text:hover) {
  background: rgba(249, 115, 22, 0.1);
  color: #EA580C;
  border-radius: 8px;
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
   INPUT & FORM ELEMENTS - 2025 Modern Design
   ======================================== */

/* Input Fields */
:deep(.el-input__wrapper) {
  border-radius: 10px;
  box-shadow: 0 0 0 1px #E5E7EB inset,
              0 1px 2px rgba(0, 0, 0, 0.05);
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  font-size: 14px;
  background: white;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #9CA3AF inset,
              0 2px 4px rgba(0, 0, 0, 0.06);
}

:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px #F97316 inset,
              0 4px 8px rgba(249, 115, 22, 0.1);
  background: white;
}

:deep(.el-input__inner) {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
  font-size: 14px;
  color: #1F2937;
  font-weight: 400;
}

:deep(.el-input__inner::placeholder) {
  color: #9CA3AF;
  font-weight: 400;
}

/* Textarea */
:deep(.el-textarea__inner) {
  border-radius: 10px;
  border: 1px solid #E5E7EB;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
  font-size: 14px;
  color: #1F2937;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  background: white;
}

:deep(.el-textarea__inner:hover) {
  border-color: #9CA3AF;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.06);
}

:deep(.el-textarea__inner:focus) {
  border-color: #0EA5E9;
  box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.1),
              0 4px 8px rgba(14, 165, 233, 0.08);
  outline: none;
}

/* Select Dropdowns */
:deep(.el-select .el-input__wrapper) {
  border-radius: 10px;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
  font-size: 14px !important;
  letter-spacing: -0.1px;
}

:deep(.el-select-dropdown) {
  border-radius: 12px;
  border: 1px solid #E5E7EB;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.08),
              0 2px 8px rgba(0, 0, 0, 0.04);
  padding: 6px;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
}

:deep(.el-select-dropdown__item) {
  font-size: 14px;
  padding: 10px 14px;
  color: #4B5563;
  border-radius: 8px;
  margin-bottom: 2px;
  transition: all 0.2s ease;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
  letter-spacing: -0.1px;
}

:deep(.el-select-dropdown__item:hover) {
  background: linear-gradient(135deg, #F3F4F6 0%, #F9FAFB 100%);
  color: #0EA5E9;
  transform: translateX(2px);
}

:deep(.el-select-dropdown__item.selected) {
  background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
  color: #0EA5E9;
  font-weight: 600;
}

/* Dropdown Menu (User Menu) */
:deep(.el-dropdown-menu) {
  border-radius: 12px;
  border: 1px solid #E5E7EB;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.08),
              0 2px 8px rgba(0, 0, 0, 0.04);
  padding: 6px;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
}

:deep(.el-dropdown-menu__item) {
  font-size: 14px;
  padding: 10px 14px;
  color: #4B5563;
  border-radius: 8px;
  margin-bottom: 2px;
  transition: all 0.2s ease;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
  letter-spacing: -0.1px;
}

:deep(.el-dropdown-menu__item:hover) {
  background: linear-gradient(135deg, #F3F4F6 0%, #F9FAFB 100%);
  color: #0EA5E9;
  transform: translateX(2px);
}

:deep(.el-dropdown-menu__item--divided) {
  border-top: 1px solid #E5E7EB;
  margin-top: 6px;
}

/* Radio Buttons - Modern 2025 */
:deep(.el-radio__inner) {
  border-radius: 50%;
  border: 2px solid #D1D5DB;
  width: 16px;
  height: 16px;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

:deep(.el-radio__input.is-checked .el-radio__inner) {
  background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
  border-color: #F97316;
  box-shadow: 0 0 0 3px rgba(249, 115, 22, 0.15),
              0 2px 4px rgba(249, 115, 22, 0.2);
}

:deep(.el-radio__input.is-checked + .el-radio__label) {
  color: #F97316;
  font-weight: 600;
}

:deep(.el-radio:hover .el-radio__inner) {
  border-color: #F97316;
}

:deep(.el-radio__label) {
  font-size: 14px;
  color: #4B5563;
  font-weight: 500;
}

/* Checkboxes - Modern 2025 */
:deep(.el-checkbox__inner) {
  border-radius: 5px;
  border: 2px solid #D1D5DB;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

:deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  border-color: #10B981;
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.15),
              0 2px 4px rgba(16, 185, 129, 0.2);
}

:deep(.el-checkbox__input.is-checked + .el-checkbox__label) {
  color: #10B981;
  font-weight: 600;
}

:deep(.el-checkbox:hover .el-checkbox__inner) {
  border-color: #10B981;
}

:deep(.el-checkbox__label) {
  font-size: 14px;
  color: #4B5563;
  font-weight: 500;
}

/* Switch - Modern 2025 */
:deep(.el-switch__core) {
  border-radius: 12px;
  height: 24px;
  background: #D1D5DB;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

:deep(.el-switch.is-checked .el-switch__core) {
  background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
  box-shadow: 0 2px 8px rgba(249, 115, 22, 0.3),
              0 0 0 3px rgba(249, 115, 22, 0.1);
}

:deep(.el-switch__action) {
  width: 18px;
  height: 18px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
}

:deep(.el-switch__label) {
  color: white;
  font-weight: 600;
  font-size: 13px;
}

:deep(.el-switch__label.is-active) {
  color: white;
}

/* Sliders - Modern with Gradient */
:deep(.el-slider__runway) {
  background: linear-gradient(90deg, #F3F4F6 0%, #E5E7EB 100%);
  height: 8px;
  border-radius: 12px;
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.05);
}

:deep(.el-slider__bar) {
  background: linear-gradient(90deg, #F97316 0%, #EA580C 100%);
  height: 8px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(249, 115, 22, 0.25),
              0 0 0 1px rgba(249, 115, 22, 0.1);
}

:deep(.el-slider__button) {
  width: 22px;
  height: 22px;
  border: 3px solid white;
  background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
  box-shadow: 0 4px 12px rgba(249, 115, 22, 0.35),
              0 0 0 3px rgba(249, 115, 22, 0.15);
  transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}

:deep(.el-slider__button:hover) {
  transform: scale(1.2);
  box-shadow: 0 6px 16px rgba(249, 115, 22, 0.4),
              0 0 0 4px rgba(249, 115, 22, 0.2);
}

:deep(.el-slider__button:active) {
  transform: scale(1.1);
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
    flex: 1 1 0;
    min-height: 0;
  }
  
  .filters-section {
    flex: 0 0 auto;
    width: 100%;
  }
  
  .graph-section {
    min-width: 100%;
    flex: 1 1 0;
    min-height: 0;
  }
  
  .bottom-row {
    flex: 0 0 40%;
    min-height: 0;
  }
}

/* ========================================
   VIS-NETWORK MANIPULATION TOOLBAR - 2025 MODERN
   ======================================== */

/* Manipulation Container */
:deep(.vis-manipulation) {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(249, 250, 251, 0.95) 100%) !important;
  backdrop-filter: blur(10px) !important;
  -webkit-backdrop-filter: blur(10px) !important;
  border-top: 1px solid #E5E7EB !important;
  box-shadow: 0 -4px 24px rgba(0, 0, 0, 0.08) !important;
  height: 48px !important;
  padding: 8px 16px !important;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
}

/* Manipulation Buttons */
:deep(.vis-button) {
  background: linear-gradient(135deg, #FFFFFF 0%, #F9FAFB 100%) !important;
  border: 1px solid #E5E7EB !important;
  border-radius: 10px !important;
  color: #1F2937 !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  padding: 8px 16px !important;
  margin: 0 6px !important;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05) !important;
  cursor: pointer !important;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
  letter-spacing: -0.1px !important;
}

:deep(.vis-button:hover) {
  background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%) !important;
  border-color: #0EA5E9 !important;
  color: #0284C7 !important;
  box-shadow: 0 4px 8px rgba(14, 165, 233, 0.15) !important;
  transform: translateY(-1px) !important;
}

:deep(.vis-button:active) {
  transform: translateY(0) !important;
  box-shadow: 0 1px 2px rgba(14, 165, 233, 0.1) !important;
}

/* Specific Button Styles */
:deep(.vis-edit) {
  background: linear-gradient(135deg, #F97316 0%, #EA580C 100%) !important;
  border: none !important;
  color: white !important;
  font-weight: 600 !important;
  box-shadow: 0 2px 8px rgba(249, 115, 22, 0.25) !important;
}

:deep(.vis-edit:hover) {
  background: linear-gradient(135deg, #FB923C 0%, #F97316 100%) !important;
  box-shadow: 0 4px 12px rgba(249, 115, 22, 0.35) !important;
  color: white !important;
}

:deep(.vis-delete) {
  background: linear-gradient(135deg, #FEE2E2 0%, #FECACA 100%) !important;
  border-color: #FCA5A5 !important;
  color: #DC2626 !important;
}

:deep(.vis-delete:hover) {
  background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%) !important;
  border-color: #DC2626 !important;
  color: white !important;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.35) !important;
}

:deep(.vis-back) {
  background: linear-gradient(135deg, #F3F4F6 0%, #E5E7EB 100%) !important;
  border-color: #D1D5DB !important;
  color: #6B7280 !important;
}

:deep(.vis-back:hover) {
  background: linear-gradient(135deg, #E5E7EB 0%, #D1D5DB 100%) !important;
  color: #374151 !important;
}

/* Manipulation Label/Text */
:deep(.vis-manipulation .vis-label) {
  font-size: 14px !important;
  color: #4B5563 !important;
  font-weight: 500 !important;
  margin: 0 12px !important;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
  letter-spacing: -0.1px !important;
}

/* Close/Cancel Button */
:deep(.vis-close) {
  background: transparent !important;
  border: none !important;
  color: #9CA3AF !important;
  font-size: 24px !important;
  font-weight: 300 !important;
  padding: 4px 8px !important;
  transition: all 0.25s ease !important;
  border-radius: 8px !important;
}

:deep(.vis-close:hover) {
  background: rgba(239, 68, 68, 0.1) !important;
  color: #EF4444 !important;
  transform: scale(1.1) !important;
}

/* Manipulation Separator */
:deep(.vis-separator-line) {
  background: #E5E7EB !important;
  width: 1px !important;
  margin: 0 8px !important;
}

/* Modern Icons (Override default vis-network icons) */
:deep(.vis-button::before) {
  font-size: 16px !important;
  margin-right: 6px !important;
}
</style>

<style>
/* Global Element Plus Theme Override - Uses CSS variables set by theme system */
.el-button--primary {
  background-color: var(--el-color-primary, var(--theme-primary, #F97316));
  border-color: var(--el-color-primary, var(--theme-primary, #F97316));
}

.el-button--primary:hover,
.el-button--primary:focus {
  background-color: var(--el-color-primary-light-3, var(--theme-primary-light, #FB923C));
  border-color: var(--el-color-primary-light-3, var(--theme-primary-light, #FB923C));
}

.el-button--primary:active {
  background-color: var(--el-color-primary-dark-2, var(--theme-primary-dark, #EA580C));
  border-color: var(--el-color-primary-dark-2, var(--theme-primary-dark, #EA580C));
}
</style>
