<template>
  <div ref="editorRoot" class="edge-editor-table">
    <div class="editor-title">
      <span class="title-label">Edge Information</span>
      <span v-if="currentU && currentV" class="title-value">
        : {{ currentU }} to {{ currentV }}
        <span v-if="currentUType && currentVType" class="type-info">({{ currentUType }} → {{ currentVType }})</span>
      </span>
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
              <el-input-number
                v-if="config.key === 'lag'"
                v-model="lag"
                :min="0"
                :step="1"
                size="small"
                :controls="false"
                style="width: 100px;"
              />

              <el-input-number
                v-else-if="config.key === 'inputLength'"
                v-model="input_len"
                :min="1"
                size="small"
                :controls="false"
                style="width: 100px;"
              />

              <el-radio-group
                v-else-if="config.key === 'effectDirection'"
                v-model="scaleSign"
                size="small"
              >
                <el-radio label="+">Positive</el-radio>
                <el-radio label="-">Negative</el-radio>
              </el-radio-group>

              <div v-else-if="config.key === 'effectScale'" class="inline-inputs">
                <el-button size="small" @click="changeSign">
                  {{ scaleSign }}
                </el-button>
                <el-input-number
                  v-model="absScale"
                  :min="0"
                  :max="100"
                  size="small"
                  :controls="false"
                  style="width: 100px;"
                />
              </div>

              <div v-else-if="config.key === 'functional'" class="functional-config">
                <el-select v-model="functionalType" size="small" placeholder="Select functional type" style="width: 180px;">
                  <el-option label="Neural Learner" value="neural_learner" />
                  <el-option label="Template" value="template" />
                </el-select>
              </div>

              <el-input-number
                v-else-if="config.key === 'effectDuration'"
                v-model="effect_len"
                :min="0"
                :max="100"
                size="small"
                :controls="false"
                style="width: 100px;"
              />

              <div v-else-if="config.key === 'catMapping'" class="mapping-compact">
                <div v-for="(uenc, label) in uValEncode" :key="uenc" class="mapping-row">
                  <span class="map-from">{{ label }}</span>
                  <span class="map-arrow">→</span>
                  <el-select v-model="mapping[uenc]" size="small" style="width: 150px;">
                    <el-option v-for="(venc, vlabel) in vValEncode" :key="venc" :label="vlabel" :value="venc" />
                  </el-select>
                </div>
              </div>

              <el-radio-group
                v-else-if="config.key === 'oppositeRigger'"
                v-model="flip"
                size="small"
              >
                <el-radio :label="true">Yes</el-radio>
                <el-radio :label="false">No</el-radio>
              </el-radio-group>

              <div v-else-if="config.key === 'activationRange'" class="range-slider">
                <div class="range-preview">{{ lowUp[0] }} ~ {{ lowUp[1] }}</div>
                <el-slider
                  v-model="lowUp"
                  range
                  :step="comp_opts.lowUpStep"
                  :min="uRange[0]"
                  :max="uRange[1]"
                  :marks="lowUpMarks"
                  size="small"
                />
              </div>

              <div v-else-if="config.key === 'categoryTriggers'" class="category-checks">
                <el-checkbox
                  v-for="key in Object.keys(categoryBools)"
                  :key="key"
                  v-model="categoryBools[key]"
                  size="small"
                >
                  {{ key }}
                </el-checkbox>
              </div>

              <div v-else-if="config.key === 'spectrum'" class="spectrum-compact">
                <div v-for="(_, index) in mapping" :key="index" class="spectrum-row">
                  <span class="range-start">{{ index === '0' ? uRange[0] : spectrum[parseInt(index) - 1] }}</span>
                  <el-select v-model="mapping[index]" clearable size="small" style="width: 120px;">
                    <el-option
                      v-for="(cInd, cItem) in nonLocatedV"
                      :key="cInd"
                      :label="cItem"
                      :value="cItem"
                    />
                  </el-select>
                  <span class="range-end">
                    <template v-if="parseInt(index) < Object.keys(mapping).length - 1">
                      <el-input-number
                        v-model="spectrum[parseInt(index)]"
                        size="small"
                        :controls="false"
                        :min="parseInt(index) === 0 ? uRange[0] : spectrum[parseInt(index) - 1]"
                        :max="parseInt(index) === spectrum.length - 1 ? uRange[1] : spectrum[parseInt(index) + 1]"
                        :step="0.01"
                        style="width: 100px;"
                      />
                    </template>
                    <template v-else>
                      {{ uRange[1] }}
                    </template>
                  </span>
                </div>
              </div>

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
              <div v-if="config.key === 'catMapping'" class="value-display multiline" :class="{ empty: getCatMappingRows().length === 0 }">
                <template v-if="getCatMappingRows().length > 0">
                  <div v-for="row in getCatMappingRows()" :key="row">{{ row }}</div>
                </template>
                <template v-else>No mapping configured</template>
              </div>

              <div v-else-if="config.key === 'categoryTriggers'" class="value-display multiline" :class="{ empty: getActiveCategoryTriggers().length === 0 }">
                <template v-if="getActiveCategoryTriggers().length > 0">
                  {{ getActiveCategoryTriggers().join(', ') }}
                </template>
                <template v-else>No triggers selected</template>
              </div>

              <div v-else-if="config.key === 'spectrum'" class="value-display multiline" :class="{ empty: getSpectrumRows().length === 0 }">
                <template v-if="getSpectrumRows().length > 0">
                  <div v-for="row in getSpectrumRows()" :key="row">{{ row }}</div>
                </template>
                <template v-else>No spectrum configured</template>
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
  </div>
</template>

<script>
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
      internalUType: null,
      internalVType: null,
      internalDbEdge: null,
      internalEditType: 'create',
      internalU: '',
      internalV: '',
      originalEdgeId: '',
      originalLag: 0,
      selectedConfigKey: null,
      activeEditingKey: null,
      editingSnapshot: null,
      rowRefs: {},
      activeConfigKeys: ['lag', 'inputLength'],
      comp_opts: {
        lowUpStep: 0.01
      },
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
      return this.allConfigs.filter(config => this.activeConfigKeys.includes(config.key))
    },

    availableConfigs() {
      return this.allConfigs.filter(config => {
        if (this.activeConfigKeys.includes(config.key)) return false
        if (config.requiresType === 'continuous' && !this.vCon) return false

        if (config.requiresEdgeType) {
          const checks = {
            catToCat: this.uCatVCat,
            binToBin: this.uBinVBin,
            conToBin: this.uConVBin,
            catToBin: this.uCatVBin,
            conToCat: this.uConVCat
          }
          if (!checks[config.requiresEdgeType]) return false
        }

        return true
      })
    }
  },

  mounted() {
    this.initializeEdge()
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
        memo: ''
      }
    },

    initializeEdge() {
      this.applyEdgeData(this.dbEdge || {})
    },

    applyEdgeData(edgeData) {
      const defaults = this.getDefaults()
      this.originalEdgeId = edgeData.id || ''
      this.originalLag = edgeData.lag || 0
      this.lag = edgeData.lag ?? defaults.lag
      this.input_len = edgeData.input_len ?? defaults.input_len
      this.scaleSign = edgeData.scale_sign || ((edgeData.scale ?? 1) >= 0 ? '+' : '-')
      this.absScale = Math.abs(edgeData.scale ?? defaults.absScale)
      this.functionalType = edgeData.functional_type || defaults.functionalType
      this.effect_len = edgeData.effect_len ?? defaults.effect_len
      this.mapping = { ...(edgeData.mapping || {}) }
      this.flip = edgeData.flip ?? defaults.flip
      this.lowUp = edgeData.low_up ? [...edgeData.low_up] : [...defaults.lowUp]
      this.spectrum = edgeData.spectrum ? [...edgeData.spectrum] : []
      this.memo = edgeData.memo || defaults.memo
      this.categoryBools = {}

      if (this.uCatVBin) {
        Object.keys(this.uValEncode).forEach(key => {
          this.categoryBools[key] = edgeData.category_bools?.[key] || false
        })
      }

      this.activeConfigKeys = ['lag', 'inputLength']
      if (this.vCon && (edgeData.scale !== undefined || edgeData.effect_len !== undefined)) {
        this.activeConfigKeys.push('effectDirection', 'effectScale')
      }
      if (edgeData.functional_type) this.activeConfigKeys.push('functional')
      if (edgeData.effect_len !== undefined && this.vCon) this.activeConfigKeys.push('effectDuration')
      if (this.uCatVCat && Object.keys(this.mapping).length > 0) this.activeConfigKeys.push('catMapping')
      if (this.uBinVBin && edgeData.flip !== undefined) this.activeConfigKeys.push('oppositeRigger')
      if (this.uConVBin && edgeData.low_up) this.activeConfigKeys.push('activationRange')
      if (this.uCatVBin && Object.keys(this.categoryBools).length > 0) this.activeConfigKeys.push('categoryTriggers')
      if (this.uConVCat && (Object.keys(this.mapping).length > 0 || this.spectrum.length > 0)) this.activeConfigKeys.push('spectrum')
      if (this.memo) this.activeConfigKeys.push('memo')
      this.activeConfigKeys = Array.from(new Set(this.activeConfigKeys))

      this.activeEditingKey = null
      this.editingSnapshot = null
    },

    setData(uType, vType, edgeData) {
      this.internalUType = uType
      this.internalVType = vType
      this.internalDbEdge = edgeData
      if (edgeData?.from) this.internalU = edgeData.from
      if (edgeData?.to) this.internalV = edgeData.to
      this.applyEdgeData(edgeData || {})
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
        lag: this.lag,
        input_len: this.input_len,
        scaleSign: this.scaleSign,
        absScale: this.absScale,
        functionalType: this.functionalType,
        effect_len: this.effect_len,
        mapping: { ...this.mapping },
        flip: this.flip,
        lowUp: [...this.lowUp],
        categoryBools: { ...this.categoryBools },
        spectrum: [...this.spectrum],
        memo: this.memo,
        activeConfigKeys: [...this.activeConfigKeys]
      }
    },

    restoreSnapshot(snapshot) {
      if (!snapshot) return
      this.lag = snapshot.lag
      this.input_len = snapshot.input_len
      this.scaleSign = snapshot.scaleSign
      this.absScale = snapshot.absScale
      this.functionalType = snapshot.functionalType
      this.effect_len = snapshot.effect_len
      this.mapping = { ...snapshot.mapping }
      this.flip = snapshot.flip
      this.lowUp = [...snapshot.lowUp]
      this.categoryBools = { ...snapshot.categoryBools }
      this.spectrum = [...snapshot.spectrum]
      this.memo = snapshot.memo
      this.activeConfigKeys = [...snapshot.activeConfigKeys]
    },

    startEditing(key) {
      if (this.activeEditingKey === key) return
      if (this.activeEditingKey) {
        this.abortEditing()
      }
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

    changeSign() {
      this.scaleSign = this.scaleSign === '+' ? '-' : '+'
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

    isConfigEmpty(key) {
      if (key === 'functional') return !this.functionalType
      if (key === 'memo') return !this.memo
      if (key === 'catMapping') return Object.keys(this.mapping).length === 0
      if (key === 'categoryTriggers') return this.getActiveCategoryTriggers().length === 0
      if (key === 'spectrum') return this.getSpectrumRows().length === 0
      return false
    },

    formatConfigValue(key) {
      if (key === 'lag') return String(this.lag)
      if (key === 'inputLength') return String(this.input_len)
      if (key === 'effectDirection') return this.scaleSign === '+' ? 'Positive' : 'Negative'
      if (key === 'effectScale') return `${this.scaleSign}${this.absScale}`
      if (key === 'functional') return this.functionalType || 'No functional selected'
      if (key === 'effectDuration') return String(this.effect_len)
      if (key === 'oppositeRigger') return this.flip ? 'Yes' : 'No'
      if (key === 'activationRange') return `${this.lowUp[0]} to ${this.lowUp[1]}`
      if (key === 'memo') return this.memo || 'No memo'
      return ''
    },

    getCatMappingRows() {
      if (!this.uCatVCat) return []
      return Object.entries(this.mapping)
        .filter(([, target]) => target !== null && target !== undefined && target !== '')
        .map(([sourceCode, targetCode]) => {
          const sourceLabel = Object.keys(this.uValEncode).find(label => this.uValEncode[label] === sourceCode) || sourceCode
          const targetLabel = Object.keys(this.vValEncode).find(label => this.vValEncode[label] === targetCode) || targetCode
          return `${sourceLabel} -> ${targetLabel}`
        })
    },

    getActiveCategoryTriggers() {
      return Object.keys(this.categoryBools).filter(key => this.categoryBools[key])
    },

    getSpectrumRows() {
      if (!this.uConVCat || Object.keys(this.mapping).length === 0) return []
      return Object.keys(this.mapping).map((index, numericIndex) => {
        const start = numericIndex === 0 ? this.uRange[0] : this.spectrum[numericIndex - 1]
        const end = numericIndex < this.spectrum.length ? this.spectrum[numericIndex] : this.uRange[1]
        return `${start} to ${end} -> ${this.mapping[index] || 'unassigned'}`
      })
    },

    clearPropertyValue(key) {
      const defaults = this.getDefaults()
      if (key === 'effectDirection') this.scaleSign = defaults.scaleSign
      if (key === 'effectScale') {
        this.scaleSign = defaults.scaleSign
        this.absScale = defaults.absScale
      }
      if (key === 'functional') this.functionalType = defaults.functionalType
      if (key === 'effectDuration') this.effect_len = defaults.effect_len
      if (key === 'catMapping') this.mapping = {}
      if (key === 'oppositeRigger') this.flip = defaults.flip
      if (key === 'activationRange') this.lowUp = [...defaults.lowUp]
      if (key === 'categoryTriggers') {
        Object.keys(this.categoryBools).forEach(category => {
          this.categoryBools[category] = false
        })
      }
      if (key === 'spectrum') {
        this.mapping = {}
        this.spectrum = []
      }
      if (key === 'memo') this.memo = ''
    },

    buildData() {
      const data = {
        from: this.currentU,
        to: this.currentV,
        lag: this.lag,
        input_len: this.input_len,
        oldEdgeId: this.originalEdgeId,
        old_lag: this.originalLag
      }

      if (this.activeConfigKeys.includes('memo') && this.memo) {
        data.memo = this.memo
      }
      if (this.vCon && (this.activeConfigKeys.includes('effectScale') || this.activeConfigKeys.includes('effectDirection'))) {
        data.scale = this.scaleSign === '+' ? this.absScale : -this.absScale
      }
      if (this.activeConfigKeys.includes('effectDuration') && this.vCon) {
        data.effect_len = this.effect_len
      }
      if (this.activeConfigKeys.includes('functional') && this.functionalType) {
        data.functional_type = this.functionalType
      }
      if (this.activeConfigKeys.includes('catMapping') && this.uCatVCat) {
        data.mapping = { ...this.mapping }
      }
      if (this.activeConfigKeys.includes('oppositeRigger') && this.uBinVBin) {
        data.flip = this.flip
      }
      if (this.activeConfigKeys.includes('activationRange') && this.uConVBin) {
        data.low_up = [...this.lowUp]
      }
      if (this.activeConfigKeys.includes('categoryTriggers') && this.uCatVBin) {
        data.category_bools = { ...this.categoryBools }
      }
      if (this.activeConfigKeys.includes('spectrum') && this.uConVCat) {
        data.mapping = { ...this.mapping }
        data.spectrum = [...this.spectrum]
      }

      return data
    },

    emitSave() {
      this.$emit('save-edge', {
        edit_type: this.currentEditType,
        data: this.buildData()
      })
    },

    saveProperty() {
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

.type-info {
  font-size: 13px;
  font-weight: 500;
  color: #5B6B77;
}

.config-table {
  border: 1px solid #E4E9ED;
  border-radius: 6px;
  overflow: hidden;
}

.table-header {
  display: grid;
  grid-template-columns: minmax(160px, 200px) 1fr minmax(170px, 210px);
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
  background: #ECFEFF;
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
  display: block;
  white-space: pre-wrap;
}

.value-display.empty {
  color: #9CA3AF;
}

.inline-inputs {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.mapping-compact,
.category-checks,
.range-slider,
.spectrum-compact,
.functional-config {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.mapping-row,
.spectrum-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.map-from {
  font-weight: 600;
  color: #2D3748;
  min-width: 80px;
}

.map-arrow {
  color: #6B7280;
}

.range-preview {
  font-size: 12px;
  color: #687783;
}

.range-start,
.range-end {
  min-width: 52px;
  font-size: 12px;
  color: #4B5563;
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
