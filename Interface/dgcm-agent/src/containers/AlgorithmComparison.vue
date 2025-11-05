<template>
  <div class="comparison-container">
    <!-- Algorithm Selection & Controls -->
    <el-card class="control-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span class="card-title">
            <el-icon><MagicStick /></el-icon>
            Discovery Algorithm
          </span>
        </div>
      </template>
      
      <div class="algorithm-controls">
        <el-select 
          v-model="selectedAlgorithm" 
          placeholder="Select Algorithm" 
          size="large"
          @change="loadAlgorithmResults"
        >
          <el-option
            v-for="algo in availableAlgorithms"
            :key="algo"
            :label="algo"
            :value="algo"
          >
            <span style="float: left">{{ algo }}</span>
            <span style="float: right; color: #8492a6; font-size: 13px">
              {{ getAlgorithmStatus(algo) }}
            </span>
          </el-option>
        </el-select>
        
        <el-button 
          type="primary" 
          :icon="VideoPlay" 
          @click="runDiscovery"
          :loading="isRunning"
        >
          {{ isRunning ? 'Running...' : 'Run Discovery' }}
        </el-button>
        
        <el-button 
          :icon="Refresh" 
          @click="refreshResults"
        >
          Refresh
        </el-button>
      </div>
    </el-card>

    <!-- Metrics Dashboard -->
    <div class="metrics-grid" v-if="currentResults">
      <el-card class="metric-card" shadow="hover">
        <div class="metric-content">
          <div class="metric-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <el-icon><Trophy /></el-icon>
          </div>
          <div class="metric-details">
            <div class="metric-value">{{ (currentResults.metrics.f1_score * 100).toFixed(1) }}%</div>
            <div class="metric-label">F1 Score</div>
          </div>
        </div>
      </el-card>

      <el-card class="metric-card" shadow="hover">
        <div class="metric-content">
          <div class="metric-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <el-icon><Check /></el-icon>
          </div>
          <div class="metric-details">
            <div class="metric-value">{{ (currentResults.metrics.precision * 100).toFixed(1) }}%</div>
            <div class="metric-label">Precision</div>
          </div>
        </div>
      </el-card>

      <el-card class="metric-card" shadow="hover">
        <div class="metric-content">
          <div class="metric-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            <el-icon><Aim /></el-icon>
          </div>
          <div class="metric-details">
            <div class="metric-value">{{ (currentResults.metrics.recall * 100).toFixed(1) }}%</div>
            <div class="metric-label">Recall</div>
          </div>
        </div>
      </el-card>

      <el-card class="metric-card" shadow="hover">
        <div class="metric-content">
          <div class="metric-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
            <el-icon><Connection /></el-icon>
          </div>
          <div class="metric-details">
            <div class="metric-value">{{ currentResults.metrics.sid.toFixed(1) }}</div>
            <div class="metric-label">SID</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Comparison View -->
    <div class="comparison-view" v-if="currentResults && comparisonData">
      <el-card shadow="hover">
        <template #header>
          <div class="card-header">
            <span class="card-title">
              <el-icon><View /></el-icon>
              Edge Comparison
            </span>
            <div class="comparison-stats">
              <el-tag type="success" size="small">
                <el-icon><Check /></el-icon>
                {{ comparisonData.summary.matches }} Matches
              </el-tag>
              <el-tag type="danger" size="small">
                <el-icon><Close /></el-icon>
                {{ comparisonData.summary.missing }} Missing
              </el-tag>
              <el-tag type="warning" size="small">
                <el-icon><Plus /></el-icon>
                {{ comparisonData.summary.extra }} Extra
              </el-tag>
              <el-tag type="info" size="small">
                <el-icon><Timer /></el-icon>
                {{ comparisonData.summary.lag_mismatch }} Lag Mismatch
              </el-tag>
            </div>
          </div>
        </template>

        <!-- Edge List with Reconciliation -->
        <div class="edge-list">
          <!-- Matched Edges -->
          <div v-if="comparisonData.matches.length > 0" class="edge-section">
            <div class="section-header">
              <el-icon color="#67c23a"><Check /></el-icon>
              <span>Matched Edges ({{ comparisonData.matches.length }})</span>
            </div>
            <div class="edge-items">
              <div v-for="(edge, idx) in comparisonData.matches" :key="`match-${idx}`" class="edge-item match">
                <div class="edge-info">
                  <span class="edge-label">{{ edge.from }} → {{ edge.to }}</span>
                  <el-tag size="small" type="info">Lag {{ edge.lag }}</el-tag>
                  <span class="confidence">{{ getEdgeConfidence(edge) }}</span>
                </div>
                <div class="edge-actions">
                  <el-icon color="#67c23a"><CircleCheck /></el-icon>
                </div>
              </div>
            </div>
          </div>

          <!-- Missing Edges -->
          <div v-if="comparisonData.missing.length > 0" class="edge-section">
            <div class="section-header">
              <el-icon color="#f56c6c"><Close /></el-icon>
              <span>Missing Edges ({{ comparisonData.missing.length }})</span>
            </div>
            <div class="edge-items">
              <div v-for="(edge, idx) in comparisonData.missing" :key="`missing-${idx}`" class="edge-item missing">
                <div class="edge-info">
                  <span class="edge-label">{{ edge.from }} → {{ edge.to }}</span>
                  <el-tag size="small" type="info">Lag {{ edge.lag }}</el-tag>
                  <el-tag size="small" type="danger">Not Discovered</el-tag>
                </div>
                <div class="edge-actions">
                  <el-tooltip content="Keep in expert graph" placement="top">
                    <el-button size="small" type="danger" :icon="Close" circle />
                  </el-tooltip>
                </div>
              </div>
            </div>
          </div>

          <!-- Extra Edges (Discovered but not in expert) -->
          <div v-if="comparisonData.extra.length > 0" class="edge-section">
            <div class="section-header">
              <el-icon color="#e6a23c"><Plus /></el-icon>
              <span>Extra Edges ({{ comparisonData.extra.length }})</span>
            </div>
            <div class="edge-items">
              <div v-for="(edge, idx) in comparisonData.extra" :key="`extra-${idx}`" class="edge-item extra">
                <div class="edge-info">
                  <span class="edge-label">{{ edge.from }} → {{ edge.to }}</span>
                  <el-tag size="small" type="info">Lag {{ edge.lag }}</el-tag>
                  <span class="confidence">{{ getEdgeConfidence(edge) }}</span>
                </div>
                <div class="edge-actions">
                  <el-tooltip content="Accept & add to graph" placement="top">
                    <el-button size="small" type="success" :icon="Check" circle @click="acceptEdge(edge)" />
                  </el-tooltip>
                  <el-tooltip content="Reject" placement="top">
                    <el-button size="small" type="danger" :icon="Close" circle @click="rejectEdge(edge)" />
                  </el-tooltip>
                </div>
              </div>
            </div>
          </div>

          <!-- Lag Mismatch Edges -->
          <div v-if="comparisonData.lagMismatch.length > 0" class="edge-section">
            <div class="section-header">
              <el-icon color="#909399"><Timer /></el-icon>
              <span>Lag Mismatch ({{ comparisonData.lagMismatch.length }})</span>
            </div>
            <div class="edge-items">
              <div v-for="(edge, idx) in comparisonData.lagMismatch" :key="`mismatch-${idx}`" class="edge-item mismatch">
                <div class="edge-info">
                  <span class="edge-label">{{ edge.from }} → {{ edge.to }}</span>
                  <el-tag size="small" type="warning">Expert: Lag {{ edge.lag }}</el-tag>
                  <el-tag size="small" type="info">Discovered: Lag {{ getDiscoveredLag(edge) }}</el-tag>
                </div>
                <div class="edge-actions">
                  <el-tooltip content="Keep expert lag" placement="top">
                    <el-button size="small" type="primary" :icon="Back" circle />
                  </el-tooltip>
                  <el-tooltip content="Use discovered lag" placement="top">
                    <el-button size="small" type="success" :icon="Right" circle @click="updateLag(edge)" />
                  </el-tooltip>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Batch Actions -->
        <div class="batch-actions">
          <el-button type="success" :icon="Check" @click="acceptAllExtra">
            Accept All Extra Edges
          </el-button>
          <el-button type="danger" :icon="Close" @click="rejectAllExtra">
            Reject All Extra Edges
          </el-button>
          <el-button type="warning" :icon="Right" @click="applyAllLagChanges">
            Apply All Lag Changes
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- Empty State -->
    <el-card v-if="!currentResults" shadow="hover" class="empty-state-card">
      <el-empty description="Select an algorithm to view comparison results">
        <el-icon :size="80" color="#cbd5e0"><MagicStick /></el-icon>
      </el-empty>
    </el-card>
  </div>
</template>

<script>
import { 
  getDiscoveryResults, 
  runDiscoveryAlgorithm,
  expertGraph,
  compareGraphs 
} from '@/mocks/discoveryResults.js'

export default {
  name: 'AlgorithmComparison',
  props: {
    expertEdges: {
      type: Array,
      default: () => []
    }
  },
  data() {
    return {
      availableAlgorithms: ['PCMCI', 'DYNOTEARS', 'VarLiNGAM', 'TCDF', 'NGM', 'CUTS+'],
      selectedAlgorithm: null,
      currentResults: null,
      comparisonData: null,
      isRunning: false,
      acceptedEdges: [],
      rejectedEdges: []
    }
  },
  methods: {
    async loadAlgorithmResults() {
      if (!this.selectedAlgorithm) return
      
      try {
        const results = await getDiscoveryResults(this.selectedAlgorithm)
        this.currentResults = results
        
        // Use expertEdges prop if provided, otherwise use mock expert graph
        const expert = this.expertEdges.length > 0 ? this.expertEdges : expertGraph.edges
        this.comparisonData = compareGraphs(expert, results.edges)
        
        this.$message.success(`Loaded ${this.selectedAlgorithm} results`)
      } catch (error) {
        this.$message.error('Failed to load discovery results')
        console.error(error)
      }
    },

    async runDiscovery() {
      if (!this.selectedAlgorithm) {
        this.$message.warning('Please select an algorithm first')
        return
      }
      
      this.isRunning = true
      try {
        // TODO API: Replace with actual discovery run
        await runDiscoveryAlgorithm(this.selectedAlgorithm)
        this.$message.success(`${this.selectedAlgorithm} discovery started`)
        
        // Simulate completion and reload
        setTimeout(() => {
          this.loadAlgorithmResults()
          this.isRunning = false
        }, 2000)
      } catch (error) {
        this.$message.error('Failed to run discovery')
        this.isRunning = false
      }
    },

    async refreshResults() {
      if (this.selectedAlgorithm) {
        await this.loadAlgorithmResults()
      }
    },

    getAlgorithmStatus() {
      // Mock status - in real app, fetch from API
      // TODO API: Fetch actual status for specific algorithm
      return 'Ready'
    },

    getEdgeConfidence(edge) {
      const confidence = edge.confidence || 0
      return `${(confidence * 100).toFixed(0)}% confidence`
    },

    getDiscoveredLag(expertEdge) {
      if (!this.currentResults) return '?'
      const discovered = this.currentResults.edges.find(
        e => e.from === expertEdge.from && e.to === expertEdge.to
      )
      return discovered ? discovered.lag : '?'
    },

    acceptEdge(edge) {
      this.acceptedEdges.push(edge)
      this.$emit('accept-edge', edge)
      this.$message.success(`Accepted edge: ${edge.from} → ${edge.to}`)
      
      // Remove from extra list
      const index = this.comparisonData.extra.indexOf(edge)
      if (index > -1) {
        this.comparisonData.extra.splice(index, 1)
        this.comparisonData.matches.push({ ...edge, status: 'match' })
        this.comparisonData.summary.extra--
        this.comparisonData.summary.matches++
      }
    },

    rejectEdge(edge) {
      this.rejectedEdges.push(edge)
      this.$message.info(`Rejected edge: ${edge.from} → ${edge.to}`)
      
      // Remove from extra list
      const index = this.comparisonData.extra.indexOf(edge)
      if (index > -1) {
        this.comparisonData.extra.splice(index, 1)
        this.comparisonData.summary.extra--
      }
    },

    updateLag(edge) {
      const newLag = this.getDiscoveredLag(edge)
      this.$emit('update-edge-lag', { ...edge, newLag })
      this.$message.success(`Updated lag for ${edge.from} → ${edge.to} to ${newLag}`)
      
      // Move from mismatch to matches
      const index = this.comparisonData.lagMismatch.indexOf(edge)
      if (index > -1) {
        this.comparisonData.lagMismatch.splice(index, 1)
        this.comparisonData.matches.push({ ...edge, lag: newLag, status: 'match' })
        this.comparisonData.summary.lag_mismatch--
        this.comparisonData.summary.matches++
      }
    },

    acceptAllExtra() {
      const count = this.comparisonData.extra.length
      this.comparisonData.extra.forEach(edge => {
        this.acceptedEdges.push(edge)
        this.$emit('accept-edge', edge)
      })
      
      this.comparisonData.matches.push(...this.comparisonData.extra)
      this.comparisonData.summary.matches += count
      this.comparisonData.extra = []
      this.comparisonData.summary.extra = 0
      
      this.$message.success(`Accepted ${count} edges`)
    },

    rejectAllExtra() {
      const count = this.comparisonData.extra.length
      this.rejectedEdges.push(...this.comparisonData.extra)
      this.comparisonData.extra = []
      this.comparisonData.summary.extra = 0
      this.$message.info(`Rejected ${count} edges`)
    },

    applyAllLagChanges() {
      const count = this.comparisonData.lagMismatch.length
      this.comparisonData.lagMismatch.forEach(edge => {
        this.updateLag(edge)
      })
      this.$message.success(`Applied ${count} lag changes`)
    }
  },
  mounted() {
    // Auto-load first algorithm if available
    if (this.availableAlgorithms.length > 0) {
      this.selectedAlgorithm = this.availableAlgorithms[0]
      this.loadAlgorithmResults()
    }
  }
}
</script>

<style scoped>
.comparison-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.control-card {
  border-radius: 12px;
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

.algorithm-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}

.algorithm-controls .el-select {
  flex: 1;
  max-width: 300px;
}

/* Metrics Grid */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.metric-card {
  border-radius: 12px;
  transition: all 0.3s ease;
}

.metric-card:hover {
  transform: translateY(-4px);
}

.metric-content {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px;
}

.metric-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 28px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.metric-details {
  flex: 1;
}

.metric-value {
  font-size: 24px;
  font-weight: 700;
  color: #2d3748;
  line-height: 1.2;
}

.metric-label {
  font-size: 13px;
  color: #718096;
  font-weight: 500;
  margin-top: 4px;
}

/* Comparison View */
.comparison-view {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.comparison-stats {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* Edge List */
.edge-list {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.edge-section {
  border-radius: 8px;
  overflow: hidden;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 15px;
  color: #2d3748;
  padding: 12px 16px;
  background: #f7fafc;
  border-left: 4px solid;
}

.edge-section:nth-child(1) .section-header {
  border-left-color: #67c23a;
}

.edge-section:nth-child(2) .section-header {
  border-left-color: #f56c6c;
}

.edge-section:nth-child(3) .section-header {
  border-left-color: #e6a23c;
}

.edge-section:nth-child(4) .section-header {
  border-left-color: #909399;
}

.edge-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
}

.edge-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-radius: 8px;
  border: 2px solid;
  transition: all 0.2s ease;
}

.edge-item:hover {
  transform: translateX(4px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.edge-item.match {
  background: #f0f9ff;
  border-color: #67c23a;
}

.edge-item.missing {
  background: #fff5f5;
  border-color: #f56c6c;
}

.edge-item.extra {
  background: #fffbf0;
  border-color: #e6a23c;
}

.edge-item.mismatch {
  background: #fafafa;
  border-color: #909399;
}

.edge-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.edge-label {
  font-weight: 600;
  color: #2d3748;
  font-size: 14px;
  min-width: 120px;
}

.confidence {
  font-size: 12px;
  color: #718096;
}

.edge-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

/* Batch Actions */
.batch-actions {
  margin-top: 24px;
  padding-top: 16px;
  border-top: 2px solid #e2e8f0;
  display: flex;
  gap: 12px;
  justify-content: center;
}

/* Empty State */
.empty-state-card {
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>

