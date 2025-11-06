<template>
  <div class="node-editor-table">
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

          <!-- Range (Continuous) -->
          <div v-if="config.key === 'range'" class="inline-inputs">
            <el-input-number v-model="valRange[0]" :max="valRange[1]" size="small" :controls="false" style="width: 70px;"/>
            <span>to</span>
            <el-input-number v-model="valRange[1]" :min="valRange[0]" size="small" :controls="false" style="width: 70px;"/>
            <span class="muted">Offset:</span>
            <el-input-number v-model="valOffset" size="small" :controls="false" style="width: 70px;"/>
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
            :icon="Close" 
            text
            type="danger"/>
        </div>
      </div>

      <!-- Add New Config Row -->
      <div v-if="!addingConfig" class="table-row add-row">
        <div class="col-full" @click="addingConfig = true">
          <el-button size="small" :icon="Plus" text type="primary">
            Add Configuration
          </el-button>
        </div>
      </div>

      <!-- Config Selector -->
      <div v-if="addingConfig" class="table-row selector-row">
        <div class="col-key">
          <el-select 
            v-model="selectedConfigKey" 
            placeholder="Select configuration"
            size="small"
            style="width: 100%;"
            @change="confirmAddConfig">
            <el-option
              v-for="option in availableConfigs"
              :key="option.key"
              :label="option.label"
              :value="option.key">
              <span style="font-weight: 600;">{{ option.label }}</span>
              <span style="font-size: 12px; color: #9BA6B0; margin-left: 8px;">{{ option.description }}</span>
            </el-option>
          </el-select>
        </div>
        <div class="col-value"></div>
        <div class="col-actions">
          <el-button @click="cancelAddConfig" size="small" :icon="Close" text/>
        </div>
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
import { Plus, Close, Check } from '@element-plus/icons-vue'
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
      
      // Node data
      nodeName: '',
      nodeType: 'continuous',
      valRange: [0, 1],
      valOffset: 0,
      valChips: [],
      memo: '',
      
      // UI state
      addingConfig: false,
      selectedConfigKey: null,
      showCategoryInput: false,
      newItemInputValue: '',
      alertShow: false,
      alertMsg: '',
      internalEditType: 'create',

      // Always visible configs
      defaultConfigs: ['nodeName', 'nodeType'],
      
      // Currently active configs
      activeConfigKeys: ['nodeName', 'nodeType'],

      // All available configurations
      allConfigs: [
        { key: 'nodeName', label: 'Node Name', description: 'Unique identifier', removable: false },
        { key: 'nodeType', label: 'Type', description: 'continuous / categorical / binary', removable: false },
        { key: 'range', label: 'Value Range', description: 'Min, max, and offset for continuous', removable: true, requiresType: 'continuous' },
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
      if (newType === 'continuous' && !this.activeConfigKeys.includes('range')) {
        this.activeConfigKeys.push('range')
      } else if (newType === 'categorical' && !this.activeConfigKeys.includes('categories')) {
        this.activeConfigKeys.push('categories')
      }

      // Remove incompatible configs
      if (newType !== 'continuous') {
        const rangeIndex = this.activeConfigKeys.indexOf('range')
        if (rangeIndex > -1) this.activeConfigKeys.splice(rangeIndex, 1)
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
        valRange: [0, 1],
        valOffset: 0,
        valChips: [],
        memo: ''
      }

      if (this.dbNode && Object.keys(this.dbNode).length > 0) {
        this.nodeName = this.dbNode.id || defaults.nodeName
        this.nodeType = this.dbNode.type || defaults.nodeType
        this.valRange = this.dbNode.range || defaults.valRange
        this.valOffset = this.dbNode.offset || defaults.valOffset
        this.valChips = this.dbNode.val_encode ? Object.keys(this.dbNode.val_encode) : defaults.valChips
        this.memo = this.dbNode.memo || defaults.memo

        // Set active configs based on node data
        this.activeConfigKeys = ['nodeName', 'nodeType']
        
        if (this.nodeType === 'continuous') {
          this.activeConfigKeys.push('range')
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
        valRange: [0, 1],
        valOffset: 0,
        valChips: [],
        memo: ''
      }

      this.nodeName = nodeData.id || defaults.nodeName
      this.nodeType = nodeData.type || defaults.nodeType
      this.valRange = nodeData.range || defaults.valRange
      this.valOffset = nodeData.offset || defaults.valOffset
      this.valChips = nodeData.val_encode ? Object.keys(nodeData.val_encode) : defaults.valChips
      this.memo = nodeData.memo || defaults.memo

      // Set active configs based on node data
      this.activeConfigKeys = ['nodeName', 'nodeType']
      
      if (this.nodeType === 'continuous') {
        this.activeConfigKeys.push('range')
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
        this.addingConfig = false
        this.selectedConfigKey = null
      }
    },

    cancelAddConfig() {
      this.addingConfig = false
      this.selectedConfigKey = null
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
        memo: this.memo
      }

      if (this.nodeType === 'continuous') {
        attr.range = this.valRange
        attr.offset = this.valOffset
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

/* Table Structure */
.config-table {
  border: 1px solid #E4E9ED;
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 12px;
}

.table-header {
  display: grid;
  grid-template-columns: 200px 1fr 40px;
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
  grid-template-columns: 200px 1fr 40px;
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

.selector-row {
  background: #FFFBF0;
  border: 2px solid #FFB627;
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
  justify-content: flex-end;
  padding-top: 8px;
}

/* Responsive */
@media (max-width: 1200px) {
  .table-header,
  .table-row {
    grid-template-columns: 150px 1fr 40px;
  }
}
</style>

