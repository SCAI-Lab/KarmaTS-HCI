<template>
  <div>
      <div class="node-options super-compact">
          <!-- Single unified section with all fields in multi-column layout -->
          <div class="unified-form">
            <el-row :gutter="12">
              <!-- Left Column: Basic Info + Type-specific -->
              <el-col :span="14">
                <div class="form-group">
                  <el-row :gutter="12" style="margin-bottom: 8px;">
                    <el-col :span="12">
                      <div class="form-field">
                        <label>Node Name</label>
                        <el-input 
                          placeholder="Enter node name" 
                          v-model="nodeName" 
                          :disabled="edit_type==='edit'" 
                          @input="() => { this.alertShow=(this.nodeName==='');
                                          this.alertMsg='Node name cannot be empty';
                                        }"
                          size="small"/>
                      </div>
                    </el-col>
                    <el-col :span="12">
                      <div class="form-field">
                        <label>Node Type</label>
                        <el-radio-group v-model="nodeType" size="small">
                          <el-radio label="continuous"/>
                          <el-radio label="categorical"/>
                          <el-radio label="binary"/>
                        </el-radio-group>
                      </div>
                    </el-col>
                  </el-row>

                  <!-- Categorical Values -->
                  <div v-if="nodeType==='categorical'" style="margin-top: 8px;">
                    <label style="margin-bottom: 4px; display: block;">Possible Values</label>
            
              <div class="category-tools">              
                <el-tag
                  :key="chip"
                  @close="_remove(chip)"
                  closable
                  class="mx-1"
                  :disable-transitions="false"
                  v-for="chip in valChips"
                  round
                  size="large"
                  >
                  {{ chip }}
                </el-tag>
                <div class="input-button-wrapper">
                  <div v-if="newItemInputVisible" class="tag-input">
                    <el-input 
                        ref="newItemInput" 
                        v-model="newItemInputValue" 
                        @keyup.enter="handleInputConfirm" 
                        @blur="handleInputBlur">
                    </el-input>
                    <el-button @click="handleInputConfirm"
                               size="small"
                               type="primary"
                               
                               :disabled="newItemInputValue===''"
                               style="position: absolute; right: 1px; margin: 2px; height: 24px; width:10px; align-self: center;">
                      <el-icon>
                        <Select/>
                      </el-icon>
                    </el-button>
                  </div>
                  <el-button v-else 
                    @click="showInput" 
                    style="width:100%"
                    round>
                    <el-icon><CirclePlusFilled/></el-icon>&nbsp; Value
                  </el-button>
                </div>

            </div>
                  </div>

                  <!-- Continuous Range -->
                  <div v-if="nodeType==='continuous'" style="margin-top: 8px;">
                    <label style="margin-bottom: 4px; display: block;">Range</label>
                    <div class="range-tools-compact">            
                      <div class="range-input">
                        <span>Min</span>
                        <el-input-number v-model="valRange[0]" :max="valRange[1]" size="small" :controls="false" style="width: 80px;"></el-input-number>
                      </div>
                      <div class="range-input">
                        <span>Offset</span>
                        <el-input-number v-model="valOffset" :max="valRange[1]" :min="valRange[0]" size="small" :controls="false" style="width: 80px;"></el-input-number>
                      </div>
                      <div class="range-input">
                        <span>Max</span>
                        <el-input-number v-model="valRange[1]" :min="valRange[0]" size="small" :controls="false" style="width: 80px;"></el-input-number>
                      </div>
                    </div>
                  </div>
                </div>
              </el-col>

              <!-- Right Column: Memo + Buttons -->
              <el-col :span="10">
                <div class="form-field">
                  <label>Memo</label>
                  <el-input type="textarea"
                    id="memo" 
                    v-model="memo"
                    :rows="6"
                    placeholder="(Optional) Additional info..."
                    resize="none"></el-input>
                </div>
                <div class="control-tools-compact" style="margin-top: 8px;">
                  <el-button type="primary" @click="save" size="default" style="width: 48%;">Save</el-button>
                  <el-button @click="cancel" size="default" style="width: 48%;">Cancel</el-button>
                </div>
              </el-col>
            </el-row>
          </div>
          <div style="margin-top: 10px" v-show="alertShow">
            <el-alert title="Invalid Input" :description="alertMsg" type="error" show-icon  @close="() => { this.alertShow = false }"/>
          </div>
          


      </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
export default {
  data() {
    return {
      ...this.defaultNode(),
      edit_type: null,
      ...this.defaultOptions(),
      nodeFormData: this.defaultNode(),
    }
  },

  computed: {
    valEncode() {
      const newObject = {};
      // Helper function to get a unique integer
      const getUniqueInt = (usedValues) => {
          let i = 1;
          while (usedValues.has(i)) {
            i++;
          }
          return i;
      };
        // Set to store all values that have been used
      console.log(this.historicalEncode)
      const usedValues = new Set(Object.values(this.historicalEncode));

      this.valChips.forEach(str => {
        if (this.historicalEncode[str] !== undefined) {
          newObject[str] = this.historicalEncode[str];
        } else {
          const uniqueInt = getUniqueInt(usedValues);
          newObject[str] = uniqueInt;
          usedValues.add(uniqueInt);
        }
      });
      return newObject;
    }
  },




  methods: {
    defaultNode() {
      return {
        nodeName: '',
        memo: '',
        nodeType: '',
        is_todo: false,

        valRange: [0, 1], // continuous type  
        valOffset: 0,

        historicalEncode: {},
        valChips: []
        
      };
    },

    defaultOptions() {
      return {
        newItemInputVisible: false,
        newItemInputValue: '',
        alertShow: false,
        alertMsg: ''

      };
    },

    setData(dbNode) {
      const defaults = this.defaultNode();
      this.resetOptions();
      this._setEditorState(dbNode, defaults);
    },

    setEditMode(editMode) {
      this.edit_type = editMode;
    },

    save() {
      if (this.nodeType === '') {
        ElMessage({
          showClose: true,
          message: 'Node type cannot be empty',
          type: 'error',
        })
        return
      } 
      if (this.nodeName === '') {
        ElMessage({
          showClose: true,
          message: 'Node name cannot be empty',
          type: 'error',
        })
        return 
      }
      this.$emit('save-node', this._constructSavingData());
    },

    cancel() {

      this.$emit('cancel-node'); 
    },

    _setEditorState(dbNode, defaults) {
      this.nodeName = dbNode.id !== undefined ? dbNode.id : defaults.nodeName;
      
      this.nodeType = dbNode.type !== undefined ? dbNode.type : defaults.nodeType;
      this.memo = dbNode.memo !== undefined ? dbNode.memo : defaults.memo;
      this.is_todo = dbNode.is_todo !== undefined ? dbNode.is_todo: defaults.is_todo;

      this.valRange = dbNode.range !== undefined? dbNode.range: defaults.valRange;
      this.historicalEncode = dbNode.val_encode !== undefined ? dbNode.val_encode : defaults.historicalEncode;
      this.valChips = dbNode.val_encode !== undefined ? Object.keys(dbNode.val_encode): defaults.valChips;
      
    },

    _constructSavingData(){
      const baseInfo = {
        nodeName: this.nodeName,
      }
      // python style
      const attr = {
        is_todo: this.is_todo,
        memo: this.memo,
        type: this.nodeType,
      };

      if (this.nodeType === 'continuous') {
        attr.range = this.valRange;
        attr.offset = this.valOffset;
      }
      if (this.nodeType === 'categorical') {
        attr.val_encode = this.valEncode
      }
      
      return {
        edit_type: this.edit_type,
        data: {
          ...baseInfo,
          attr: attr,
        }
      }
    },

    _remove(item) {
      this.valChips.splice(this.valChips.indexOf(item), 1)
    },
    
    handleInputConfirm() {
      if (this.newItemInputValue) {
        if (!this.valChips.includes(this.newItemInputValue)) {
            this.valChips.push(this.newItemInputValue);
        } else {
          ElMessage({
            showClose: true,
            message: 'Duplicated Value',
            type: 'error',
          })
        }
      }
      // this.newItemInputVisible = false;
      this.newItemInputValue = '';
      this.$nextTick(() => {
        this.$refs.newItemInput.focus();
      })
    },

    handleInputBlur() {
      this.newItemInputValue = '';
      this.newItemInputVisible = false;

    },

    showInput() {
      this.newItemInputVisible = true;
      this.$nextTick(() => {
        this.$refs.newItemInput.focus();
      })
    },

    resetOptions() {
      const dopts = this.defaultOptions()
      Object.keys(dopts).forEach((key) => {
        this[key] = dopts[key];
      });
    },
  }
};
</script>

<style scoped>
.node-options {
  background: transparent;
  padding: 0;
  border-radius: 0;
  box-shadow: none;
  max-width: 100%;
  margin: 0;
}

.node-option {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background-color: white;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  border-radius: 5px;
}

.input-group {
  margin-bottom: 15px;
}

.input-button-wrapper {
    position: relative;
    min-height: 40px;
}

.input-button-wrapper > * {
    position: absolute;
    top: 0;
    left: 0;
}

/* Super Compact Layout */
.node-options.super-compact {
  background: transparent;
  padding: 0;
  margin: 0;
}

.unified-form {
  background: white;
  padding: 12px;
  border-radius: 8px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.form-field label {
  font-size: 12px;
  font-weight: 600;
  color: #4A5966;
  letter-spacing: 0.2px;
  margin-bottom: 0;
}

.control-tools-compact {
  display: flex;
  justify-content: space-between;
  gap: 8px;
}

.range-tools-compact {
  display: flex;
  gap: 8px;
  align-items: center;
}

.range-input {
  display: flex;
  flex-direction: column;
  gap: 4px;
  align-items: flex-start;
}

.range-input span {
  font-size: 11px;
  font-weight: 600;
  color: #687783;
  text-transform: uppercase;
  letter-spacing: 0.3px;
}

/* Headers */
h3 {
  color: #0066B3;
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 8px;
  margin-top: 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #0066B3;
  letter-spacing: -0.2px;
}

.range-tools{
    display: flex;
    align-items: center;
    justify-content: left;
    gap: 12px;
    padding: 16px;
    background: linear-gradient(135deg, #00A19A 0%, #007D77 100%);
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 161, 154, 0.15);
}

.flex-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: white;
    padding: 16px 20px;
    border-radius: 10px;
    min-width: 120px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    transition: all 0.3s ease;
}

.flex-item:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.flex-item .el-text {
  font-weight: 600;
  color: #0066B3;
  margin-bottom: 6px;
  text-transform: uppercase;
  font-size: 12px;
  letter-spacing: 0.5px;
}

.basic-tools {
    align-items: center;
    justify-content: left;
    flex-direction: column;
}

.basic-tools label {
    margin-bottom: 5px;
}

.basic-tools .input-container {
    width: 100%;
    flex-direction: column;
}

.category-tools {
  display: flex;
  flex-direction: row;
  border: 1px solid #E4E9ED;
  border-radius: 6px;
  align-items: center;
  padding: 8px;
  align-content: space-evenly;
  justify-content: left;
  flex-wrap: wrap;
  background: #F8FAFB;
  min-height: 60px;
  gap: 6px;
}

.category-tools:hover {
  border-color: #E67E50;
}

.tag-container {
  display: flex;
  flex-direction: row;
}

.el-tag {
  margin-right: 8px;
  margin-bottom: 8px;
  font-weight: 500;
  transition: all 0.2s ease;
}

.el-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.el-row {
  margin-bottom: 20px;
}

.input-button-wrapper {
  min-width: 80px;
}

.tag-input{
  width:100%;
  display: inline-flex;
}

.control-tools {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 2px solid #f3f4f6;
  display: flex;
  flex-direction: row;
  justify-content: flex-end;
  gap: 12px;
}

/* Buttons inherit from global App.vue styles */

.el-text {
  align-self: center;
  justify-self: center;
  font-weight: 500;
  color: #4b5563;
}

.el-col {
  display: flex;
  justify-content: left;
  align-items: center;
}

/* Radio Group Styling */
:deep(.el-radio-group) {
  display: flex;
  gap: 12px;
}

:deep(.el-radio) {
  border: 2px solid #e5e7eb;
  padding: 10px 20px;
  border-radius: 8px;
  transition: all 0.3s ease;
  background: white;
}

:deep(.el-radio:hover) {
  border-color: #667eea;
  background: #f0f4ff;
}

:deep(.el-radio.is-checked) {
  border-color: #667eea;
  background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
}

/* Input Styling */
:deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

:deep(.el-textarea__inner) {
  border-radius: 8px;
  border: 2px solid #e5e7eb;
  padding: 12px;
  transition: all 0.3s ease;
}

:deep(.el-textarea__inner:focus) {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* Alert Styling */
:deep(.el-alert) {
  border-radius: 10px;
  border: none;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.2);
}
</style>
