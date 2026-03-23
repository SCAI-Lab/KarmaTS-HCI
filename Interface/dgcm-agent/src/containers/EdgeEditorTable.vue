<template>
  <div class="edge-editor-table">
    <!-- Title -->
    <div class="editor-title">
      <span class="title-label">Edge Information</span>
      <span v-if="currentU && currentV" class="title-value">: {{ currentU }} to {{ currentV }}<span v-if="currentUType && currentVType" class="type-info"> ({{ currentUType }} → {{ currentVType }})</span></span>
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
          <!-- Lag -->
          <el-input-number 
            v-if="config.key === 'lag'"
            v-model="lag"
            :min="0"
            :step="1"
            size="small"
            :controls="false"
            style="width: 100px;"/>

          <!-- Input Length -->
          <el-input-number 
            v-if="config.key === 'inputLength'"
            v-model="input_len"
            :min="1"
            size="small"
            :controls="false"
            :disabled="!vCon"
            style="width: 100px;"/>

          <!-- Effect Direction -->
          <el-radio-group 
            v-if="config.key === 'effectDirection'"
            v-model="scaleSign"
            size="small">
            <el-radio label="+">Positive</el-radio>
            <el-radio label="-">Negative</el-radio>
          </el-radio-group>

          <!-- Effect Scale -->
          <div v-if="config.key === 'effectScale'" class="inline-inputs">
            <el-button @click="changeSign" size="small" style="padding: 6px;">
              <el-icon>
                <Plus v-if="scaleSign==='+'" />
                <Minus v-if="scaleSign==='-'" />
              </el-icon>
            </el-button>
            <el-input-number 
              v-model="absScale"
              :min="0"
              :max="100"
              size="small"
              :controls="false"
              style="width: 100px;"/>
          </div>

          <!-- Functionals -->
          <div v-if="config.key === 'functional'" class="functional-config">
            <el-select v-model="functionalType" size="small" placeholder="Select functional type" style="width: 100%;">
              <el-option label="Neural Learner" value="neural_learner"/>
              <el-option label="Template" value="template"/>
            </el-select>
          </div>

          <!-- Effect Duration -->
          <el-input-number 
            v-if="config.key === 'effectDuration'"
            v-model="effect_len"
            :min="0"
            :max="100"
            size="small"
            :controls="false"
            style="width: 100px;"/>

          <!-- Categorical Mapping -->
          <div v-if="config.key === 'catMapping'" class="mapping-compact">
            <div v-for="(uenc, label) in uValEncode" :key="uenc" class="mapping-row">
              <span class="map-from">{{ label }}</span>
              <el-icon><Right/></el-icon>
              <el-select v-model="mapping[uenc]" size="small" style="width: 150px;">
                <el-option v-for="(venc, vlabel) in vValEncode" :key="venc" :label="vlabel" :value="venc" />
              </el-select>
            </div>
          </div>

          <!-- Binary Trigger -->
          <el-radio-group 
            v-if="config.key === 'oppositeRigger'"
            v-model="flip"
            size="small">
            <el-radio :label="true">Yes</el-radio>
            <el-radio :label="false">No</el-radio>
          </el-radio-group>

          <!-- Activation Range -->
          <div v-if="config.key === 'activationRange'" class="range-slider">
            <div style="margin-bottom: 4px; font-size: 12px; color: #687783;">
              {{ lowUp[0] }} ~ {{ lowUp[1] }}
            </div>
            <el-slider 
              v-model="lowUp"
              range
              :step="comp_opts.lowUpStep"
              :min="uRange[0]"
              :max="uRange[1]"
              :marks="lowUpMarks"
              size="small"/>
          </div>

          <!-- Category Triggers -->
          <div v-if="config.key === 'categoryTriggers'" class="category-checks">
            <el-checkbox 
              v-for="key in Object.keys(categoryBools)" 
              :key="key" 
              v-model="categoryBools[key]"
              size="small">
              {{ key }}
            </el-checkbox>
          </div>

          <!-- Continuous to Categorical Spectrum -->
          <div v-if="config.key === 'spectrum'" class="spectrum-compact">
            <div v-for="(_, index) in mapping" :key="index" class="spectrum-row">
              <span class="range-start">{{ index==='0'? uRange[0]: spectrum[parseInt(index)-1] }}</span>
              <el-select v-model="mapping[index]" clearable size="small" style="width: 120px;">
                <el-option
                  v-for="(cInd, cItem) in nonLocatedV"
                  :key="cInd"
                  :label="cItem"
                  :value="cItem"/>
              </el-select>
              <span class="range-end">
                <el-dropdown 
                  v-if="parseInt(index) < Object.keys(mapping).length-1"
                  size="small"
                  split-button
                  type="primary">
                  {{ spectrum[parseInt(index)] }}
                  <template #dropdown>
                    <el-dropdown-menu>
                      <el-dropdown-item disabled>
                        <el-slider 
                          :min="parseInt(index) === 0? uRange[0]: spectrum[parseInt(index)-1]"
                          v-model="spectrum[parseInt(index)]"
                          :max="parseInt(index) === spectrum.length-1? uRange[1]: spectrum[parseInt(index)+1]"
                          :step="0.01"
                          style="width: 200px;"/>
                      </el-dropdown-item>
                    </el-dropdown-menu>
                  </template>
                </el-dropdown>
                <span v-else>{{ uRange[1] }}</span>
              </span>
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
  </div>
</template>

<script>
/* eslint-disable no-unused-vars */
import { Plus, Close, Minus, Right, Delete } from '@element-plus/icons-vue'
/* eslint-enable no-unused-vars */

export default {
  name: 'EdgeEditorTable',
  
  props: {
    u: String,
    v: String,
    uType: String,
    vType: String,
    dbEdge: Object,
    edit_type: String
  },

  data() {
    return {
      // Icons
      Plus,
      Close,
      Minus,
      Right,
      Delete,
      
      // Edge data
      lag: 0,
      input_len: 1,
      scaleSign: '+',
      absScale: 1,
      functionalType: '',
      effect_len: 1,
      mapping: {},
      flip: false,
      lowUp: [0, 1],
      categoryBools: {},
      spectrum: [],
      memo: '',

      // Internal state for ref-based usage
      internalUType: null,
      internalVType: null,
      internalDbEdge: null,
      internalEditType: 'create',
      internalU: '',
      internalV: '',
      originalEdgeId: '',
      originalLag: 0,

      // UI state
      selectedConfigKey: null,
      
      // Default visible configs
      activeConfigKeys: ['lag', 'inputLength'],

      // Configuration options
      comp_opts: {
        lowUpStep: 0.01
      },

      // All available configurations
      allConfigs: [
        { key: 'lag', label: 'Lag', description: 'Time lag steps', removable: false },
        { key: 'inputLength', label: 'Input Length', description: 'Sequence length', removable: false },
        { key: 'effectDirection', label: 'Effect Direction', description: 'Positive or negative', removable: true, requiresType: 'continuous' },
        { key: 'effectScale', label: 'Effect Scale', description: 'Magnitude of effect', removable: true, requiresType: 'continuous' },
        { key: 'functional', label: 'Functional', description: 'Neural learner/template', removable: true },
        { key: 'effectDuration', label: 'Effect Duration', description: 'Duration of effect', removable: true, requiresType: 'continuous' },
        { key: 'catMapping', label: 'Category Mapping', description: 'Map source to target categories', removable: true, requiresEdgeType: 'catToCat' },
        { key: 'oppositeRigger', label: 'Opposite Trigger', description: 'Flip binary logic', removable: true, requiresEdgeType: 'binToBin' },
        { key: 'activationRange', label: 'Activation Range', description: 'Range for binary activation', removable: true, requiresEdgeType: 'conToBin' },
        { key: 'categoryTriggers', label: 'Category Triggers', description: 'Which categories trigger', removable: true, requiresEdgeType: 'catToBin' },
        { key: 'spectrum', label: 'Value Spectrum', description: 'Continuous to category mapping', removable: true, requiresEdgeType: 'conToCat' },
        { key: 'memo', label: 'Memo', description: 'Additional notes', removable: true }
      ]
    }
  },

  computed: {
    currentU() { return this.u || this.internalU || '' },
    currentV() { return this.v || this.internalV || '' },
    currentUType() { return this.internalUType || this.uType },
    currentVType() { return this.internalVType || this.vType },
    currentDbEdge() { return this.internalDbEdge || this.dbEdge || {} },
    currentEditType() { return this.internalEditType || this.edit_type || 'create' },

    vCon() { return this.currentVType === 'continuous' },
    uCatVCat() { return this.currentUType === 'categorical' && this.currentVType === 'categorical' },
    uBinVBin() { return this.currentUType === 'binary' && this.currentVType === 'binary' },
    uConVBin() { return this.currentUType === 'continuous' && this.currentVType === 'binary' },
    uCatVBin() { return this.currentUType === 'categorical' && this.currentVType === 'binary' },
    uConVCat() { return this.currentUType === 'continuous' && this.currentVType === 'categorical' },
    uBinVCat() { return this.currentUType === 'binary' && this.currentVType === 'categorical' },

    uRange() { return this.currentDbEdge?.u_range || [0, 1] },
    uValEncode() { return this.currentDbEdge?.u_val_encode || {} },
    vValEncode() { return this.currentDbEdge?.v_val_encode || {} },
    
    lowUpMarks() {
      const marks = {}
      marks[this.uRange[0]] = String(this.uRange[0])
      marks[this.uRange[1]] = String(this.uRange[1])
      return marks
    },

    nonLocatedV() {
      const used = new Set(Object.values(this.mapping))
      const result = {}
      Object.entries(this.vValEncode).forEach(([key, val]) => {
        if (!used.has(key)) result[val] = key
      })
      return result
    },

    activeConfigs() {
      return this.allConfigs.filter(c => this.activeConfigKeys.includes(c.key))
    },

    availableConfigs() {
      return this.allConfigs.filter(c => {
        if (this.activeConfigKeys.includes(c.key)) return false
        
        // Check type requirements
        if (c.requiresType === 'continuous' && !this.vCon) return false
        
        // Check edge type requirements
        if (c.requiresEdgeType) {
          const checks = {
            catToCat: this.uCatVCat,
            binToBin: this.uBinVBin,
            conToBin: this.uConVBin,
            catToBin: this.uCatVBin,
            conToCat: this.uConVCat
          }
          if (!checks[c.requiresEdgeType]) return false
        }
        
        return true
      })
    }
  },

  mounted() {
    this.initializeEdge()
  },

  methods: {
    initializeEdge() {
      if (this.dbEdge && Object.keys(this.dbEdge).length > 0) {
        this.originalEdgeId = this.dbEdge.id || ''
        this.originalLag = this.dbEdge.lag || 0
        this.lag = this.dbEdge.lag || 0
        this.input_len = this.dbEdge.input_len || 1
        this.scaleSign = this.dbEdge.scale_sign || '+'
        this.absScale = Math.abs(this.dbEdge.scale || 1)
        this.functionalType = this.dbEdge.functional_type || ''
        this.effect_len = this.dbEdge.effect_len || 1
        this.mapping = this.dbEdge.mapping || {}
        this.flip = this.dbEdge.flip || false
        this.lowUp = this.dbEdge.low_up || [this.uRange[0], this.uRange[1]]
        this.spectrum = this.dbEdge.spectrum || []
        this.memo = this.dbEdge.memo || ''

        // Initialize category bools
        if (this.uCatVBin) {
          Object.keys(this.uValEncode).forEach(key => {
            this.categoryBools[key] = this.dbEdge.category_bools?.[key] || false
          })
        }

        // Auto-add type-specific configs
        this.activeConfigKeys = ['lag', 'inputLength']
        
        if (this.vCon) {
          this.activeConfigKeys.push('effectDirection', 'effectScale')
        }
        if (this.uCatVCat) this.activeConfigKeys.push('catMapping')
        if (this.uBinVBin) this.activeConfigKeys.push('oppositeRigger')
        if (this.uConVBin) this.activeConfigKeys.push('activationRange')
        if (this.uCatVBin) this.activeConfigKeys.push('categoryTriggers')
        if (this.uConVCat) this.activeConfigKeys.push('spectrum')
        
        if (this.memo) this.activeConfigKeys.push('memo')
      }
    },

    // Methods for compatibility with ref-based usage
    setData(uType, vType, edgeData) {
      // Store internally instead of mutating props
      this.internalUType = uType
      this.internalVType = vType
      this.internalDbEdge = edgeData
      
      // Store from/to node names from edgeData (with fallback to parsing from ID)
      if (edgeData && edgeData.from) {
        this.internalU = edgeData.from
      } else if (edgeData && edgeData.id) {
        // Fallback: parse from edge ID format "from-to-lag" or "O%from%L%lag%D%to"
        const id = edgeData.id
        if (id.includes('%')) {
          // Format: "O%from%L%lag%D%to"
          const parts = id.split('%')
          if (parts.length >= 2) this.internalU = parts[1]
          if (parts.length >= 5) this.internalV = parts[4]
        } else {
          // Format: "from-to-lag"
          const parts = id.split('-')
          if (parts.length >= 2) {
            this.internalU = parts[0]
            this.internalV = parts[1]
          }
        }
      }
      
      if (edgeData && edgeData.to) {
        this.internalV = edgeData.to
      }

      this.originalEdgeId = edgeData.id || ''
      this.originalLag = edgeData.lag || 0

      // Initialize with the data
      this.lag = edgeData.lag || 0
      this.input_len = edgeData.input_len || 1
      this.scaleSign = (edgeData.scale >= 0) ? '+' : '-'
      this.absScale = Math.abs(edgeData.scale || 1)
      this.functionalType = edgeData.functional_type || ''
      this.effect_len = edgeData.effect_len || 1
      this.mapping = edgeData.mapping || {}
      this.flip = edgeData.flip || false
      
      // Need to wait for computed properties to update
      this.$nextTick(() => {
        this.lowUp = edgeData.low_up || [this.uRange[0], this.uRange[1]]
        this.spectrum = edgeData.spectrum || []
        this.memo = edgeData.memo || ''

        // Initialize category bools
        if (this.uCatVBin) {
          this.categoryBools = {}
          Object.keys(this.uValEncode).forEach(key => {
            this.categoryBools[key] = edgeData.category_bools?.[key] || false
          })
        }

        // Auto-add type-specific configs
        this.activeConfigKeys = ['lag', 'inputLength']
        
        if (this.vCon) {
          this.activeConfigKeys.push('effectDirection', 'effectScale')
        }
        if (this.uCatVCat) this.activeConfigKeys.push('catMapping')
        if (this.uBinVBin) this.activeConfigKeys.push('oppositeRigger')
        if (this.uConVBin) this.activeConfigKeys.push('activationRange')
        if (this.uCatVBin) this.activeConfigKeys.push('categoryTriggers')
        if (this.uConVCat) this.activeConfigKeys.push('spectrum')
        
        if (this.memo) this.activeConfigKeys.push('memo')
      })
    },

    setEditMode(mode) {
      this.internalEditType = mode
    },

    changeSign() {
      this.scaleSign = this.scaleSign === '+' ? '-' : '+'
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

    save() {
      const data = {
        from: this.currentU,
        to: this.currentV,
        lag: this.lag,
        input_len: this.input_len,
        memo: this.memo,
        oldEdgeId: this.originalEdgeId,
        old_lag: this.originalLag
      }

      if (this.vCon) {
        data.scale = this.scaleSign === '+' ? this.absScale : -this.absScale
        data.effect_len = this.effect_len
      }
      
      if (this.functionalType) {
        data.functional_type = this.functionalType
      }

      if (this.uCatVCat) data.mapping = this.mapping
      if (this.uBinVBin) data.flip = this.flip
      if (this.uConVBin) data.low_up = this.lowUp
      if (this.uCatVBin) data.category_bools = this.categoryBools
      if (this.uConVCat) {
        data.mapping = this.mapping
        data.spectrum = this.spectrum
      }

      this.$emit('save-edge', {
        edit_type: this.currentEditType,
        data
      })
    },

    cancel() {
      this.$emit('cancel-edge')
    }
  },
  watch: {
    u(newVal) {
      if (newVal) this.internalU = newVal
    },
    v(newVal) {
      if (newVal) this.internalV = newVal
    }
  }
}
</script>

<style scoped>
.edge-editor-table {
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
  max-height: 450px;
  overflow-y: auto;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.table-header {
  display: grid;
  grid-template-columns: 200px 1fr 50px;
  background: linear-gradient(135deg, #F8FAFB 0%, #F1F4F7 100%);
  border-bottom: 2px solid #00A19A;
  padding: 8px 12px;
  font-size: 12px;
  font-weight: 600;
  color: #4A5966;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  position: sticky;
  top: 0;
  z-index: 10;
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

/* Functionals dropdown font consistency */
.functional-config :deep(.el-select) {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
}

.functional-config :deep(.el-select .el-input__inner) {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
  font-size: 13px !important;
}

.functional-config :deep(.el-select .el-input__suffix) {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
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
}

/* Mapping Compact */
.mapping-compact {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.mapping-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.map-from {
  font-weight: 600;
  color: #2D3748;
  min-width: 80px;
}

/* Range Slider */
.range-slider {
  padding: 8px 0;
}

/* Category Checks */
.category-checks {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

/* Spectrum Compact */
.spectrum-compact {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.spectrum-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.range-start,
.range-end {
  font-weight: 600;
  color: #687783;
  min-width: 60px;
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

<style>
/* Global style for dropdown menu items (rendered outside component via teleport) */
.el-select-dropdown__item {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif !important;
  font-size: 13px !important;
}
</style>
