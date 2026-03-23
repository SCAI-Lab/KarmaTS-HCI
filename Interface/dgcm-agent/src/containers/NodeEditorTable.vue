<template>
  <div class="node-editor-table">
    <!-- Title -->
    <div class="editor-title">
      <span class="title-label">Node Information</span>
      <span v-if="nodeName" class="title-value">: {{ nodeName }}</span>
    </div>
    
    <!-- Key-Value Table -->
    <div class="config-table">
      <div class="table-header">
        <div class="col-key">Key</div>
        <div class="col-value">Value</div>
        <div class="col-actions"></div>
      </div>

      <!-- Existing Config Rows -->
      <div v-for="config in activeConfigs" :key="config.key" class="table-row">
        <div class="col-key">
          <strong>{{ config.label }}</strong>
          <span class="key-description">{{ config.description }}</span>
        </div>
        <div class="col-value">
          <!-- Node Name -->
          <el-input 
            v-if="config.key === 'nodeName'"
            v-model="nodeName"
            size="small"
            placeholder="Enter name"/>
          
          <!-- Node Type -->
          <el-radio-group 
            v-if="config.key === 'nodeType'"
            v-model="nodeType"
            size="small">
            <el-radio label="continuous"/>
            <el-radio label="categorical"/>
            <el-radio label="binary"/>
          </el-radio-group>

          <!-- Typical Range (Continuous) -->
          <div v-if="config.key === 'typicalRange'" class="typical-range-config">
            <div class="inline-inputs">
              <span class="param-label">Min:</span>
              <el-input-number v-model="typicalRangeMin" size="small" :max="typicalRangeMax" :controls="false" style="width: 100px;"/>
              <span class="param-label">Max:</span>
              <el-input-number v-model="typicalRangeMax" size="small" :min="typicalRangeMin" :controls="false" style="width: 100px;"/>
            </div>
          </div>

          <!-- Distribution (Continuous) -->
          <div v-if="config.key === 'distribution'" class="distribution-config">
            <div class="inline-inputs" style="margin-bottom: 8px;">
              <span style="font-weight: 500; margin-right: 8px;">Type:</span>
              <el-select v-model="distributionType" size="small" style="width: 120px;">
                <el-option label="Normal" value="normal"/>
                <el-option label="Uniform" value="uniform"/>
              </el-select>
            </div>
            
            <!-- Normal Distribution Parameters -->
            <div v-if="distributionType === 'normal'" class="inline-inputs">
              <span class="param-label">Mean (μ):</span>
              <el-input-number v-model="distMean" size="small" :controls="false" style="width: 80px;"/>
              <span class="param-label">Std Dev (σ):</span>
              <el-input-number v-model="distStdDev" :min="0" size="small" :controls="false" style="width: 80px;"/>
            </div>
            
            <!-- Uniform Distribution Parameters -->
            <div v-if="distributionType === 'uniform'" class="inline-inputs">
              <span class="param-label">Min:</span>
              <el-input-number v-model="distMin" :max="distMax" size="small" :controls="false" style="width: 80px;"/>
              <span class="param-label">Max:</span>
              <el-input-number v-model="distMax" :min="distMin" size="small" :controls="false" style="width: 80px;"/>
            </div>
          </div>

          <!-- Categorical Values -->
          <div v-if="config.key === 'categories'" class="category-values">
            <el-tag
              v-for="chip in valChips"
              :key="chip"
              @close="_remove(chip)"
              closable
              size="small"
              style="margin-right: 6px; margin-bottom: 4px;">
              {{ chip }}
            </el-tag>
            <el-button 
              @click="showCategoryInput = true" 
              size="small" 
              :icon="Plus"
              v-if="!showCategoryInput">
              Add Value
            </el-button>
            <div v-if="showCategoryInput" style="display: flex; gap: 6px; margin-top: 4px;">
              <el-input 
                v-model="newItemInputValue"
                size="small"
                placeholder="New value"
                @keyup.enter="handleInputConfirm"
                style="width: 120px;"/>
              <el-button @click="handleInputConfirm" size="small" type="primary" :icon="Check"/>
              <el-button @click="showCategoryInput = false; newItemInputValue = ''" size="small" :icon="Close"/>
            </div>
          </div>

          <!-- Aggregation Mode -->
          <el-radio-group 
            v-if="config.key === 'aggregationMode'"
            v-model="aggregationMode"
            size="small">
            <el-radio label="sum">Sum</el-radio>
            <el-radio label="avg">Average</el-radio>
            <el-radio label="last">Last</el-radio>
          </el-radio-group>

          <!-- Memo -->
          <el-input 
            v-if="config.key === 'memo'"
            v-model="memo"
            type="textarea"
            :rows="2"
            resize="none"
            placeholder="Optional notes..."/>
        </div>
        <div class="col-actions">
          <el-button 
            v-if="config.removable"
            @click="removeConfig(config.key)" 
            size="small" 
            :icon="Delete" 
            circle
            type="danger"/>
        </div>
      </div>

      <!-- Add New Config Row -->
      <div class="table-row add-row">
        <div class="col-key">
          <el-select 
            v-model="selectedConfigKey" 
            placeholder="Add Configuration"
            size="small"
            style="width: 100%;"
            @change="confirmAddConfig"
            clearable>
            <el-option
              v-for="option in availableConfigs"
              :key="option.key"
              :label="option.label"
              :value="option.key">
              <span style="font-weight: 600; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif; color: #1F2937;">{{ option.label }}</span>
              <span style="font-size: 12px; color: #6B7280; margin-left: 8px; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;">{{ option.description }}</span>
            </el-option>
          </el-select>
        </div>
        <div class="col-value"></div>
        <div class="col-actions"></div>
      </div>
    </div>

    <!-- Action Buttons -->
    <div class="action-bar">
      <el-button type="primary" @click="save" size="default">Save</el-button>
      <el-button @click="cancel" size="default">Cancel</el-button>
    </div>

    <!-- Error Alert -->
    <el-alert 
      v-if="alertShow"
      :title="alertMsg"
      type="error"
      show-icon
      closable
      @close="alertShow = false"
      style="margin-top: 12px;"/>
  </div>
</template>

<script>
/* eslint-disable no-unused-vars */
import { Plus, Close, Check, Delete } from '@element-plus/icons-vue'
/* eslint-enable no-unused-vars */
import { ElMessage } from 'element-plus'

export default {
  name: 'NodeEditorTable',
  
  props: {
    dbNode: Object,
    edit_type: String
  },

  data() {
    return {
      // Icons
      Plus,
      Close,
      Check,
      Delete,
      
      // Node data
      nodeName: '',
      nodeType: 'continuous',
      valChips: [],
      memo: '',
      aggregationMode: 'sum',
      
      // Distribution parameters
      distributionType: 'normal',
      distMean: 0,
      distStdDev: 1,
      distMin: 0,
      distMax: 1,
      
      // Typical range
      typicalRangeMin: null,
      typicalRangeMax: null,
      
      // UI state
      selectedConfigKey: null,
      showCategoryInput: false,
      newItemInputValue: '',
      alertShow: false,
      alertMsg: '',
      internalEditType: 'create',
      originalNodeName: '',

      // Always visible configs
      defaultConfigs: ['nodeName', 'nodeType'],
      
      // Currently active configs
      activeConfigKeys: ['nodeName', 'nodeType'],

      // All available configurations
      allConfigs: [
        { key: 'nodeName', label: 'Node Name', description: 'Unique identifier', removable: false },
        { key: 'nodeType', label: 'Type', description: 'continuous / categorical / binary', removable: false },
        { key: 'aggregationMode', label: 'Aggregation Mode', description: 'Aggregation method', removable: true },
        { key: 'typicalRange', label: 'Typical Range', description: 'Expected min and max values', removable: true, requiresType: 'continuous' },
        { key: 'distribution', label: 'Distribution', description: 'Statistical distribution parameters', removable: true, requiresType: 'continuous' },
        { key: 'categories', label: 'Categories', description: 'Possible values for categorical', removable: true, requiresType: 'categorical' },
        { key: 'memo', label: 'Memo', description: 'Additional notes', removable: true }
      ]
    }
  },

  computed: {
    currentEditType() {
      return this.internalEditType || this.edit_type || 'create'
    },

    activeConfigs() {
      return this.allConfigs.filter(c => this.activeConfigKeys.includes(c.key))
    },

    availableConfigs() {
      return this.allConfigs.filter(c => {
        // Don't show already active configs
        if (this.activeConfigKeys.includes(c.key)) return false
        
        // Check type requirements
        if (c.requiresType && c.requiresType !== this.nodeType) return false
        
        return true
      })
    }
  },

  watch: {
    nodeType(newType) {
      // Auto-add type-specific configs
      if (newType === 'continuous' && !this.activeConfigKeys.includes('distribution')) {
        this.activeConfigKeys.push('distribution')
      } else if (newType === 'categorical' && !this.activeConfigKeys.includes('categories')) {
        this.activeConfigKeys.push('categories')
      }

      // Remove incompatible configs
      if (newType !== 'continuous') {
        const distIndex = this.activeConfigKeys.indexOf('distribution')
        if (distIndex > -1) this.activeConfigKeys.splice(distIndex, 1)
      }
      if (newType !== 'categorical') {
        const catIndex = this.activeConfigKeys.indexOf('categories')
        if (catIndex > -1) this.activeConfigKeys.splice(catIndex, 1)
      }
    }
  },

  mounted() {
    this.initializeNode()
  },

  methods: {
    initializeNode() {
      const defaults = {
        nodeName: '',
        nodeType: 'continuous',
        distributionType: 'normal',
        distMean: 0,
        distStdDev: 1,
        distMin: 0,
        distMax: 1,
        valChips: [],
        memo: '',
        aggregationMode: 'sum',
        typicalRangeMin: null,
        typicalRangeMax: null
      }

      if (this.dbNode && Object.keys(this.dbNode).length > 0) {
        this.nodeName = this.dbNode.id || defaults.nodeName
        this.originalNodeName = this.dbNode.id || defaults.nodeName
        this.nodeType = this.dbNode.type || defaults.nodeType
        this.memo = this.dbNode.memo || defaults.memo
        this.aggregationMode = this.dbNode.aggregation_mode || defaults.aggregationMode || 'sum'
        
        // Load typical range
        if (this.dbNode.typical_range && Array.isArray(this.dbNode.typical_range) && this.dbNode.typical_range.length >= 2) {
          this.typicalRangeMin = this.dbNode.typical_range[0]
          this.typicalRangeMax = this.dbNode.typical_range[1]
        }
        
        // Load distribution data (new format)
        if (this.dbNode.distribution) {
          this.distributionType = this.dbNode.distribution.type || defaults.distributionType
          if (this.distributionType === 'normal') {
            this.distMean = this.dbNode.distribution.mean ?? defaults.distMean
            this.distStdDev = this.dbNode.distribution.std_dev ?? defaults.distStdDev
          } else if (this.distributionType === 'uniform') {
            this.distMin = this.dbNode.distribution.min ?? defaults.distMin
            this.distMax = this.dbNode.distribution.max ?? defaults.distMax
          }
        } 
        // Legacy: convert old range/offset format to uniform distribution
        else if (this.dbNode.range) {
          this.distributionType = 'uniform'
          this.distMin = this.dbNode.range[0] + (this.dbNode.offset || 0)
          this.distMax = this.dbNode.range[1] + (this.dbNode.offset || 0)
        }
        
        this.valChips = this.dbNode.val_encode ? Object.keys(this.dbNode.val_encode) : defaults.valChips

        // Set active configs based on node data
        this.activeConfigKeys = ['nodeName', 'nodeType']
        
        if (this.nodeType === 'continuous') {
          if (this.typicalRangeMin !== null && this.typicalRangeMax !== null) {
            this.activeConfigKeys.push('typicalRange')
          }
          this.activeConfigKeys.push('distribution')
        } else if (this.nodeType === 'categorical' && this.valChips.length > 0) {
          this.activeConfigKeys.push('categories')
        }
        
        if (this.memo) {
          this.activeConfigKeys.push('memo')
        }
      }
    },

    // Methods for compatibility with ref-based usage
    setData(nodeData) {
      const defaults = {
        nodeName: '',
        nodeType: 'continuous',
        distributionType: 'normal',
        distMean: 0,
        distStdDev: 1,
        distMin: 0,
        distMax: 1,
        valChips: [],
        memo: '',
        aggregationMode: 'sum',
        typicalRangeMin: null,
        typicalRangeMax: null
      }

      this.nodeName = nodeData.id || defaults.nodeName
      this.originalNodeName = nodeData.id || defaults.nodeName
      this.nodeType = nodeData.type || defaults.nodeType
      this.memo = nodeData.memo || defaults.memo
      this.aggregationMode = nodeData.aggregation_mode || defaults.aggregationMode || 'sum'
      
      // Load typical range
      if (nodeData.typical_range && Array.isArray(nodeData.typical_range) && nodeData.typical_range.length >= 2) {
        this.typicalRangeMin = nodeData.typical_range[0]
        this.typicalRangeMax = nodeData.typical_range[1]
      }
      
      // Load distribution data (new format)
      if (nodeData.distribution) {
        this.distributionType = nodeData.distribution.type || defaults.distributionType
        if (this.distributionType === 'normal') {
          this.distMean = nodeData.distribution.mean ?? defaults.distMean
          this.distStdDev = nodeData.distribution.std_dev ?? defaults.distStdDev
        } else if (this.distributionType === 'uniform') {
          this.distMin = nodeData.distribution.min ?? defaults.distMin
          this.distMax = nodeData.distribution.max ?? defaults.distMax
        }
      } 
      // Legacy: convert old range/offset format to uniform distribution
      else if (nodeData.range) {
        this.distributionType = 'uniform'
        this.distMin = nodeData.range[0] + (nodeData.offset || 0)
        this.distMax = nodeData.range[1] + (nodeData.offset || 0)
      }
      
      this.valChips = nodeData.val_encode ? Object.keys(nodeData.val_encode) : defaults.valChips

      // Set active configs based on node data
      this.activeConfigKeys = ['nodeName', 'nodeType']
      
      if (this.nodeType === 'continuous') {
        if (this.typicalRangeMin !== null && this.typicalRangeMax !== null) {
          this.activeConfigKeys.push('typicalRange')
        }
        this.activeConfigKeys.push('distribution')
      } else if (this.nodeType === 'categorical' && this.valChips.length > 0) {
        this.activeConfigKeys.push('categories')
      }
      
      if (this.memo) {
        this.activeConfigKeys.push('memo')
      }
    },

    setEditMode(mode) {
      this.internalEditType = mode
    },

    confirmAddConfig() {
      if (this.selectedConfigKey) {
        this.activeConfigKeys.push(this.selectedConfigKey)
        this.selectedConfigKey = null
      }
    },

    removeConfig(key) {
      const index = this.activeConfigKeys.indexOf(key)
      if (index > -1) {
        this.activeConfigKeys.splice(index, 1)
      }
    },

    handleInputConfirm() {
      if (this.newItemInputValue) {
        if (!this.valChips.includes(this.newItemInputValue)) {
          this.valChips.push(this.newItemInputValue)
          this.newItemInputValue = ''
        } else {
          ElMessage.error('Duplicate value')
        }
      }
      this.showCategoryInput = false
    },

    _remove(item) {
      this.valChips.splice(this.valChips.indexOf(item), 1)
    },

    save() {
      // Validation
      if (this.nodeName === '') {
        this.alertMsg = 'Node name cannot be empty'
        this.alertShow = true
        return
      }

      const attr = {
        type: this.nodeType,
        memo: this.memo,
        aggregation_mode: this.aggregationMode
      }

      if (this.nodeType === 'continuous') {
        if (this.typicalRangeMin !== null && this.typicalRangeMax !== null) {
          attr.typical_range = [this.typicalRangeMin, this.typicalRangeMax]
        }
        
        attr.distribution = {
          type: this.distributionType
        }
        
        if (this.distributionType === 'normal') {
          attr.distribution.mean = this.distMean
          attr.distribution.std_dev = this.distStdDev
        } else if (this.distributionType === 'uniform') {
          attr.distribution.min = this.distMin
          attr.distribution.max = this.distMax
        }
      }
      if (this.nodeType === 'categorical') {
        const encode = {}
        this.valChips.forEach((chip, idx) => {
          encode[chip] = idx
        })
        attr.val_encode = encode
      }

      this.$emit('save-node', {
        edit_type: this.currentEditType,
        data: {
          oldNodeName: this.originalNodeName,
          nodeName: this.nodeName,
          attr: attr
        }
      })
    },

    cancel() {
      this.$emit('cancel-node')
    }
  }
}
</script>

<style scoped>
.node-editor-table {
  padding: 12px;
  background: white;
  border-radius: 8px;
}

/* Title */
.editor-title {
  margin-bottom: 16px;
  font-size: 16px;
  font-weight: 600;
  color: #2D3748;
}

.title-label {
  color: #4A5966;
}

.title-value {
  color: #0B6FB3;
  font-weight: 700;
}

/* Table Structure */
.config-table {
  border: 1px solid #E4E9ED;
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 12px;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.table-header {
  display: grid;
  grid-template-columns: 200px 1fr 50px;
  background: linear-gradient(135deg, #F8FAFB 0%, #F1F4F7 100%);
  border-bottom: 2px solid #0066B3;
  padding: 8px 12px;
  font-size: 12px;
  font-weight: 600;
  color: #4A5966;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.table-row {
  display: grid;
  grid-template-columns: 200px 1fr 50px;
  padding: 10px 12px;
  border-bottom: 1px solid #E4E9ED;
  align-items: center;
  transition: background 0.2s ease;
}

.table-row:last-child {
  border-bottom: none;
}

.table-row:hover {
  background: #F8FAFB;
}

.col-key {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: 13px;
}

.col-key strong {
  color: #2D3748;
  font-weight: 600;
}

.key-description {
  font-size: 11px;
  color: #9BA6B0;
}

.col-value {
  padding: 0 12px;
}

.col-actions {
  display: flex;
  justify-content: flex-end;
}

.col-full {
  grid-column: 1 / -1;
  cursor: pointer;
}

/* Add Row */
.add-row {
  background: transparent;
  border-bottom: none;
}

.add-row:hover {
  background: #F8FAFB;
}

/* Select dropdown font consistency */
.add-row :deep(.el-select) {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
}

.add-row :deep(.el-select .el-input__inner) {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
  font-size: 13px;
  background-color: #F97316;
  color: #FFFFFF;
  border-color: #F97316;
}

.add-row :deep(.el-select .el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.8);
}

.add-row :deep(.el-select .el-input__suffix .el-input__suffix-inner .el-select__caret) {
  color: #FFFFFF;
}

.add-row :deep(.el-select:hover .el-input__inner) {
  border-color: #FB923C;
  background-color: #FB923C;
}

.add-row :deep(.el-select.is-focus .el-input__inner) {
  border-color: #F97316;
  background-color: #F97316;
}

/* Dropdown options styling */
.add-row :deep(.el-select-dropdown) {
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
}

.add-row :deep(.el-select-dropdown .el-select-dropdown__item) {
  background-color: #FFFFFF;
  color: #1F2937;
}

.add-row :deep(.el-select-dropdown .el-select-dropdown__item:hover) {
  background-color: #F3F4F6;
  color: var(--theme-primary, #F97316);
}

.add-row :deep(.el-select-dropdown .el-select-dropdown__item.selected) {
  background-color: var(--theme-primary-lightest, #FFF7ED);
  color: var(--theme-primary-dark, #EA580C);
  font-weight: 600;
}

/* Inline Inputs */
.inline-inputs {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.inline-inputs span {
  font-size: 12px;
  color: #687783;
}

.inline-inputs span.muted {
  color: #9BA6B0;
  font-weight: 600;
  margin-left: 8px;
}

/* Distribution Config */
.distribution-config {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.param-label {
  font-size: 13px;
  color: #4A5568;
  font-weight: 500;
  min-width: 85px;
}

/* Category Values */
.category-values {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: flex-start;
}

/* Action Bar */
.action-bar {
  display: flex;
  gap: 8px;
  justify-content: center;
  padding-top: 8px;
}

/* Responsive */
@media (max-width: 1200px) {
  .table-header,
  .table-row {
    grid-template-columns: 180px 1fr 50px;
  }
}
</style>
