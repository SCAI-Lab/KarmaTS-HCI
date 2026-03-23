<template>
  <div ref="editorRoot" class="node-editor-table">
    <div class="editor-title">
      <span class="title-label">Node Information</span>
      <span v-if="nodeName" class="title-value">: {{ nodeName }}</span>
    </div>

    <div class="editor-scroll">
      <div class="config-table">
        <div class="table-header">
          <div class="col-key">Key</div>
          <div class="col-value">Value</div>
          <div class="col-actions">Actions</div>
        </div>

        <div
          v-for="config in activeConfigs"
          :key="config.key"
          :ref="el => setRowRef(config.key, el)"
          class="table-row"
          :class="{ editing: activeEditingKey === config.key }"
        >
          <div class="col-key">
            <strong>{{ config.label }}</strong>
            <span class="key-description">{{ config.description }}</span>
          </div>

          <div class="col-value">
            <template v-if="activeEditingKey === config.key">
              <el-input
                v-if="config.key === 'nodeName'"
                v-model="nodeName"
                size="small"
                placeholder="Enter name"
              />

              <el-radio-group
                v-else-if="config.key === 'nodeType'"
                v-model="nodeType"
                size="small"
              >
                <el-radio label="continuous">continuous</el-radio>
                <el-radio label="categorical">categorical</el-radio>
                <el-radio label="binary">binary</el-radio>
              </el-radio-group>

              <div v-else-if="config.key === 'typicalRange'" class="typical-range-config">
                <div class="inline-inputs">
                  <span class="param-label">Min:</span>
                  <el-input-number
                    v-model="typicalRangeMin"
                    size="small"
                    :max="typicalRangeMax"
                    :controls="false"
                    style="width: 100px;"
                  />
                  <span class="param-label">Max:</span>
                  <el-input-number
                    v-model="typicalRangeMax"
                    size="small"
                    :min="typicalRangeMin"
                    :controls="false"
                    style="width: 100px;"
                  />
                </div>
              </div>

              <div v-else-if="config.key === 'distribution'" class="distribution-config">
                <div class="inline-inputs distribution-type-row">
                  <span class="param-label strong">Type:</span>
                  <el-select v-model="distributionType" size="small" style="width: 140px;">
                    <el-option label="Normal" value="normal" />
                    <el-option label="Uniform" value="uniform" />
                  </el-select>
                </div>

                <div v-if="distributionType === 'normal'" class="inline-inputs">
                  <span class="param-label">Mean (mu):</span>
                  <el-input-number v-model="distMean" size="small" :controls="false" style="width: 90px;" />
                  <span class="param-label">Std Dev (sigma):</span>
                  <el-input-number v-model="distStdDev" :min="0" size="small" :controls="false" style="width: 90px;" />
                </div>

                <div v-else class="inline-inputs">
                  <span class="param-label">Min:</span>
                  <el-input-number v-model="distMin" :max="distMax" size="small" :controls="false" style="width: 90px;" />
                  <span class="param-label">Max:</span>
                  <el-input-number v-model="distMax" :min="distMin" size="small" :controls="false" style="width: 90px;" />
                </div>
              </div>

              <div v-else-if="config.key === 'categories'" class="category-values">
                <div class="tag-list">
                  <el-tag
                    v-for="chip in valChips"
                    :key="chip"
                    @close="removeCategoryValue(chip)"
                    closable
                    size="small"
                  >
                    {{ chip }}
                  </el-tag>
                </div>
                <el-button
                  v-if="!showCategoryInput"
                  size="small"
                  type="primary"
                  text
                  :icon="Plus"
                  @click="showCategoryInput = true"
                >
                  Add Value
                </el-button>
                <div v-if="showCategoryInput" class="category-input-row">
                  <el-input
                    v-model="newItemInputValue"
                    size="small"
                    placeholder="New value"
                    @keyup.enter="handleInputConfirm"
                    style="width: 140px;"
                  />
                  <el-button size="small" type="primary" :icon="Check" @click="handleInputConfirm" />
                  <el-button size="small" :icon="Close" @click="resetCategoryInput" />
                </div>
              </div>

              <el-radio-group
                v-else-if="config.key === 'aggregationMode'"
                v-model="aggregationMode"
                size="small"
              >
                <el-radio label="sum">Sum</el-radio>
                <el-radio label="avg">Average</el-radio>
                <el-radio label="last">Last</el-radio>
              </el-radio-group>

              <el-input
                v-else-if="config.key === 'memo'"
                v-model="memo"
                type="textarea"
                :rows="3"
                resize="none"
                placeholder="Optional notes..."
              />
            </template>

            <template v-else>
              <div v-if="config.key === 'categories'" class="value-display">
                <div v-if="valChips.length > 0" class="tag-list">
                  <el-tag v-for="chip in valChips" :key="chip" size="small">{{ chip }}</el-tag>
                </div>
                <span v-else class="value-placeholder">No categories configured</span>
              </div>

              <div v-else-if="config.key === 'memo'" class="value-display multiline" :class="{ empty: !memo }">
                {{ memo || 'No memo' }}
              </div>

              <div v-else class="value-display" :class="{ empty: isConfigEmpty(config.key) }">
                {{ formatConfigValue(config.key) }}
              </div>
            </template>
          </div>

          <div class="col-actions">
            <template v-if="activeEditingKey === config.key">
              <el-button size="small" type="primary" @click="saveProperty(config.key)">Save</el-button>
              <el-button v-if="config.removable" size="small" type="danger" @click="deleteProperty(config.key)">Delete</el-button>
              <el-button size="small" @click="abortEditing">Abort</el-button>
            </template>

            <el-button
              v-else
              size="small"
              @click="startEditing(config.key)"
            >
              Edit
            </el-button>
          </div>
        </div>

        <div class="table-row add-row">
          <div class="col-key">
            <el-select
              v-model="selectedConfigKey"
              placeholder="Add Configuration"
              size="small"
              style="width: 100%;"
              @change="confirmAddConfig"
              clearable
              :disabled="!!activeEditingKey"
            >
              <el-option
                v-for="option in availableConfigs"
                :key="option.key"
                :label="option.label"
                :value="option.key"
              >
                <span class="add-option-label">{{ option.label }}</span>
                <span class="add-option-desc">{{ option.description }}</span>
              </el-option>
            </el-select>
          </div>
          <div class="col-value"></div>
          <div class="col-actions"></div>
        </div>
      </div>
    </div>

    <el-alert
      v-if="alertShow"
      :title="alertMsg"
      type="error"
      show-icon
      closable
      @close="alertShow = false"
      style="margin-top: 12px;"
    />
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
      Plus,
      Close,
      Check,
      nodeName: '',
      nodeType: 'continuous',
      valChips: [],
      memo: '',
      aggregationMode: 'sum',
      distributionType: 'normal',
      distMean: 0,
      distStdDev: 1,
      distMin: 0,
      distMax: 1,
      typicalRangeMin: null,
      typicalRangeMax: null,
      selectedConfigKey: null,
      showCategoryInput: false,
      newItemInputValue: '',
      alertShow: false,
      alertMsg: '',
      internalEditType: 'create',
      originalNodeName: '',
      activeEditingKey: null,
      editingSnapshot: null,
      rowRefs: {},
      defaultConfigs: ['nodeName', 'nodeType'],
      activeConfigKeys: ['nodeName', 'nodeType'],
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
      return this.allConfigs.filter(config => this.activeConfigKeys.includes(config.key))
    },

    availableConfigs() {
      return this.allConfigs.filter(config => {
        if (this.activeConfigKeys.includes(config.key)) return false
        if (config.requiresType && config.requiresType !== this.nodeType) return false
        return true
      })
    }
  },

  watch: {
    nodeType(newType) {
      if (newType === 'continuous' && !this.activeConfigKeys.includes('distribution')) {
        this.activeConfigKeys.push('distribution')
      } else if (newType === 'categorical' && !this.activeConfigKeys.includes('categories')) {
        this.activeConfigKeys.push('categories')
      }

      if (newType !== 'continuous') {
        this.activeConfigKeys = this.activeConfigKeys.filter(key => key !== 'distribution' && key !== 'typicalRange')
      }
      if (newType !== 'categorical') {
        this.activeConfigKeys = this.activeConfigKeys.filter(key => key !== 'categories')
      }
    }
  },

  mounted() {
    this.initializeNode()
    document.addEventListener('mousedown', this.handleDocumentPointerDown, true)
    document.addEventListener('focusin', this.handleDocumentFocusIn, true)
    window.addEventListener('blur', this.handleWindowBlur)
  },

  beforeUnmount() {
    document.removeEventListener('mousedown', this.handleDocumentPointerDown, true)
    document.removeEventListener('focusin', this.handleDocumentFocusIn, true)
    window.removeEventListener('blur', this.handleWindowBlur)
  },

  methods: {
    getDefaults() {
      return {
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
    },

    initializeNode() {
      this.applyNodeData(this.dbNode || {})
      this.activeEditingKey = null
      this.editingSnapshot = null
    },

    applyNodeData(nodeData) {
      const defaults = this.getDefaults()
      this.nodeName = nodeData.id || defaults.nodeName
      this.originalNodeName = nodeData.id || defaults.nodeName
      this.nodeType = nodeData.type || defaults.nodeType
      this.memo = nodeData.memo || defaults.memo
      this.aggregationMode = nodeData.aggregation_mode || defaults.aggregationMode
      this.typicalRangeMin = null
      this.typicalRangeMax = null
      this.distMean = defaults.distMean
      this.distStdDev = defaults.distStdDev
      this.distMin = defaults.distMin
      this.distMax = defaults.distMax
      this.distributionType = defaults.distributionType
      this.valChips = nodeData.val_encode ? Object.keys(nodeData.val_encode) : []
      this.showCategoryInput = false
      this.newItemInputValue = ''

      if (Array.isArray(nodeData.typical_range) && nodeData.typical_range.length >= 2) {
        this.typicalRangeMin = nodeData.typical_range[0]
        this.typicalRangeMax = nodeData.typical_range[1]
      }

      if (nodeData.distribution) {
        this.distributionType = nodeData.distribution.type || defaults.distributionType
        if (this.distributionType === 'normal') {
          this.distMean = nodeData.distribution.mean ?? defaults.distMean
          this.distStdDev = nodeData.distribution.std_dev ?? defaults.distStdDev
        } else {
          this.distMin = nodeData.distribution.min ?? defaults.distMin
          this.distMax = nodeData.distribution.max ?? defaults.distMax
        }
      } else if (nodeData.range) {
        this.distributionType = 'uniform'
        this.distMin = nodeData.range[0] + (nodeData.offset || 0)
        this.distMax = nodeData.range[1] + (nodeData.offset || 0)
      }

      this.activeConfigKeys = ['nodeName', 'nodeType']
      if (this.nodeType === 'continuous') {
        if (this.typicalRangeMin !== null && this.typicalRangeMax !== null) {
          this.activeConfigKeys.push('typicalRange')
        }
        if (nodeData.distribution || nodeData.range) {
          this.activeConfigKeys.push('distribution')
        }
      } else if (this.nodeType === 'categorical' && this.valChips.length > 0) {
        this.activeConfigKeys.push('categories')
      }

      if (nodeData.aggregation_mode) {
        this.activeConfigKeys.push('aggregationMode')
      }
      if (this.memo) {
        this.activeConfigKeys.push('memo')
      }

      this.activeConfigKeys = Array.from(new Set(this.activeConfigKeys))
    },

    setData(nodeData) {
      this.applyNodeData(nodeData || {})
      this.activeEditingKey = null
      this.editingSnapshot = null
    },

    setEditMode(mode) {
      this.internalEditType = mode
    },

    setRowRef(key, element) {
      if (element) {
        this.rowRefs[key] = element
      } else {
        delete this.rowRefs[key]
      }
    },

    takeSnapshot() {
      return {
        nodeName: this.nodeName,
        nodeType: this.nodeType,
        valChips: [...this.valChips],
        memo: this.memo,
        aggregationMode: this.aggregationMode,
        distributionType: this.distributionType,
        distMean: this.distMean,
        distStdDev: this.distStdDev,
        distMin: this.distMin,
        distMax: this.distMax,
        typicalRangeMin: this.typicalRangeMin,
        typicalRangeMax: this.typicalRangeMax,
        activeConfigKeys: [...this.activeConfigKeys]
      }
    },

    restoreSnapshot(snapshot) {
      if (!snapshot) return
      this.nodeName = snapshot.nodeName
      this.nodeType = snapshot.nodeType
      this.valChips = [...snapshot.valChips]
      this.memo = snapshot.memo
      this.aggregationMode = snapshot.aggregationMode
      this.distributionType = snapshot.distributionType
      this.distMean = snapshot.distMean
      this.distStdDev = snapshot.distStdDev
      this.distMin = snapshot.distMin
      this.distMax = snapshot.distMax
      this.typicalRangeMin = snapshot.typicalRangeMin
      this.typicalRangeMax = snapshot.typicalRangeMax
      this.activeConfigKeys = [...snapshot.activeConfigKeys]
      this.resetCategoryInput()
    },

    startEditing(key) {
      if (this.activeEditingKey === key) return
      if (this.activeEditingKey) {
        this.abortEditing()
      }
      this.alertShow = false
      this.editingSnapshot = this.takeSnapshot()
      this.activeEditingKey = key
    },

    abortEditing() {
      this.restoreSnapshot(this.editingSnapshot)
      this.activeEditingKey = null
      this.editingSnapshot = null
    },

    isIgnoredFocusTarget(target) {
      return typeof Element !== 'undefined' &&
        target instanceof Element &&
        !!target.closest('.el-popper')
    },

    handleDocumentPointerDown(event) {
      if (!this.activeEditingKey) return
      const activeRow = this.rowRefs[this.activeEditingKey]
      if (activeRow && activeRow.contains(event.target)) return
      if (this.isIgnoredFocusTarget(event.target)) return
      this.abortEditing()
    },

    handleDocumentFocusIn(event) {
      if (!this.activeEditingKey) return
      const activeRow = this.rowRefs[this.activeEditingKey]
      if (activeRow && activeRow.contains(event.target)) return
      if (this.isIgnoredFocusTarget(event.target)) return
      this.abortEditing()
    },

    handleWindowBlur() {
      if (!this.activeEditingKey) return
      this.abortEditing()
    },

    confirmAddConfig() {
      if (!this.selectedConfigKey) return
      if (this.activeEditingKey) {
        this.abortEditing()
      }
      if (!this.activeConfigKeys.includes(this.selectedConfigKey)) {
        this.activeConfigKeys.push(this.selectedConfigKey)
      }
      const nextKey = this.selectedConfigKey
      this.selectedConfigKey = null
      this.startEditing(nextKey)
    },

    resetCategoryInput() {
      this.showCategoryInput = false
      this.newItemInputValue = ''
    },

    handleInputConfirm() {
      if (!this.newItemInputValue) return
      if (this.valChips.includes(this.newItemInputValue)) {
        ElMessage.error('Duplicate value')
        return
      }
      this.valChips.push(this.newItemInputValue)
      this.newItemInputValue = ''
      this.showCategoryInput = false
    },

    removeCategoryValue(item) {
      this.valChips = this.valChips.filter(chip => chip !== item)
    },

    isConfigEmpty(key) {
      if (key === 'nodeName') return !this.nodeName
      if (key === 'typicalRange') return this.typicalRangeMin === null || this.typicalRangeMax === null
      if (key === 'distribution') return false
      if (key === 'categories') return this.valChips.length === 0
      if (key === 'aggregationMode') return !this.aggregationMode
      if (key === 'memo') return !this.memo
      return false
    },

    formatConfigValue(key) {
      if (key === 'nodeName') return this.nodeName || 'Unnamed node'
      if (key === 'nodeType') return this.nodeType || 'continuous'
      if (key === 'typicalRange') {
        return this.typicalRangeMin !== null && this.typicalRangeMax !== null
          ? `${this.typicalRangeMin} to ${this.typicalRangeMax}`
          : 'Range not set'
      }
      if (key === 'distribution') {
        if (this.distributionType === 'normal') {
          return `Normal: mu=${this.distMean}, sigma=${this.distStdDev}`
        }
        return `Uniform: ${this.distMin} to ${this.distMax}`
      }
      if (key === 'aggregationMode') return this.aggregationMode || 'Aggregation not set'
      if (key === 'memo') return this.memo || 'No memo'
      return ''
    },

    clearPropertyValue(key) {
      const defaults = this.getDefaults()
      if (key === 'aggregationMode') this.aggregationMode = defaults.aggregationMode
      if (key === 'typicalRange') {
        this.typicalRangeMin = null
        this.typicalRangeMax = null
      }
      if (key === 'distribution') {
        this.distributionType = defaults.distributionType
        this.distMean = defaults.distMean
        this.distStdDev = defaults.distStdDev
        this.distMin = defaults.distMin
        this.distMax = defaults.distMax
      }
      if (key === 'categories') {
        this.valChips = []
        this.resetCategoryInput()
      }
      if (key === 'memo') this.memo = ''
    },

    validateProperty(key) {
      this.alertShow = false
      if (!this.nodeName) {
        this.alertMsg = key === 'nodeName' ? 'Node name cannot be empty' : 'Set Node Name before saving other properties'
        this.alertShow = true
        return false
      }
      return true
    },

    buildAttr() {
      const attr = {
        type: this.nodeType
      }

      if (this.activeConfigKeys.includes('memo') && this.memo) {
        attr.memo = this.memo
      }
      if (this.activeConfigKeys.includes('aggregationMode')) {
        attr.aggregation_mode = this.aggregationMode
      }

      if (this.nodeType === 'continuous') {
        if (
          this.activeConfigKeys.includes('typicalRange') &&
          this.typicalRangeMin !== null &&
          this.typicalRangeMax !== null
        ) {
          attr.typical_range = [this.typicalRangeMin, this.typicalRangeMax]
        }

        if (this.activeConfigKeys.includes('distribution')) {
          attr.distribution = { type: this.distributionType }
          if (this.distributionType === 'normal') {
            attr.distribution.mean = this.distMean
            attr.distribution.std_dev = this.distStdDev
          } else {
            attr.distribution.min = this.distMin
            attr.distribution.max = this.distMax
          }
        }
      }

      if (this.nodeType === 'categorical' && this.activeConfigKeys.includes('categories')) {
        const encode = {}
        this.valChips.forEach((chip, index) => {
          encode[chip] = index
        })
        attr.val_encode = encode
      }

      return attr
    },

    emitSave() {
      this.$emit('save-node', {
        edit_type: this.currentEditType,
        data: {
          oldNodeName: this.originalNodeName,
          nodeName: this.nodeName,
          attr: this.buildAttr()
        }
      })
    },

    saveProperty(key) {
      if (!this.validateProperty(key)) return
      this.activeEditingKey = null
      this.editingSnapshot = null
      this.emitSave()
    },

    deleteProperty(key) {
      if (!this.activeConfigKeys.includes(key)) return
      this.clearPropertyValue(key)
      this.activeConfigKeys = this.activeConfigKeys.filter(configKey => configKey !== key)
      this.activeEditingKey = null
      this.editingSnapshot = null
      if (this.currentEditType !== 'add') {
        this.emitSave()
      }
    },

    cancel() {
      this.$emit('cancel-node')
    }
  }
}
</script>

<style scoped>
.node-editor-table {
  height: 100%;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding: 12px;
  background: white;
  border-radius: 8px;
}

.editor-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding-right: 6px;
}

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

.config-table {
  border: 1px solid #E4E9ED;
  border-radius: 6px;
  overflow: hidden;
  max-width: 100%;
  margin-left: auto;
  margin-right: auto;
}

.table-header {
  display: grid;
  grid-template-columns: minmax(160px, 200px) 1fr minmax(170px, 210px);
  background: linear-gradient(135deg, #F8FAFB 0%, #F1F4F7 100%);
  border-bottom: 2px solid #0066B3;
  padding: 8px 12px;
  font-size: 12px;
  font-weight: 600;
  color: #4A5966;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  position: sticky;
  top: 0;
  z-index: 5;
}

.table-row {
  display: grid;
  grid-template-columns: minmax(160px, 200px) 1fr minmax(170px, 210px);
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

.table-row.editing {
  background: #FFF7ED;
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
  min-width: 0;
  padding: 0 12px;
}

.col-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  flex-wrap: wrap;
}

.value-display {
  min-height: 32px;
  display: flex;
  align-items: center;
  color: #1F2937;
  font-size: 13px;
  line-height: 1.45;
}

.value-display.multiline {
  white-space: pre-wrap;
  align-items: flex-start;
}

.value-display.empty,
.value-placeholder {
  color: #9CA3AF;
}

.inline-inputs {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.distribution-config,
.category-values {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.distribution-type-row .strong {
  font-weight: 600;
}

.param-label {
  font-size: 12px;
  color: #4B5563;
  white-space: nowrap;
}

.category-input-row {
  display: flex;
  gap: 6px;
  align-items: center;
  flex-wrap: wrap;
}

.tag-list {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.add-row {
  background: transparent;
}

.add-row:hover {
  background: #F8FAFB;
}

.add-option-label {
  font-weight: 600;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
  color: #1F2937;
}

.add-option-desc {
  font-size: 12px;
  color: #6B7280;
  margin-left: 8px;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
}
</style>
