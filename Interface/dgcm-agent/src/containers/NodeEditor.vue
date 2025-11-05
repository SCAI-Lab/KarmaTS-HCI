<template>
  <div>
      <div class="node-options">
          <div class="basic-tools">
            <h3>Basic Infomation</h3>
            <el-row style="justify-items: center;">
                  <el-col :span="5"><el-text>Node Name:</el-text></el-col>
                  <el-col :span="8">
                    <el-input 
                    placeholder="Placeholder" 
                    v-model="nodeName" :disabled="edit_type==='edit'" 
                    @input="() => { this.alertShow=(this.nodeName==='');
                                    this.alertMsg='Node name cannot be empty';
                                  }"/>
                  </el-col>
            </el-row>
            <el-row>
              <el-col :span="5"><el-text>Node Type:</el-text></el-col>
                  <el-col :span="19">
                    <el-radio-group v-model="nodeType">
                      <el-radio label="continuous"/>
                      <el-radio label="categorical"/>
                      <el-radio label="binary"/>
                    </el-radio-group>
              </el-col>
            </el-row>

                  
                  <!-- <el-select v-model="nodeType" id="nodeType">
                      <el-option :key="item.key" :value="item.modelValue" :text="item.text" v-for="item in typeOptions"></el-option>
                  </el-select> -->
              
          </div>


          <div v-if="nodeType==='categorical'">
            <h3>For Categorical Variables: Add Possible Values</h3>
            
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

          
          <div v-if="nodeType==='continuous'">
                <h3>Range for continuous variable</h3>

                <div class="range-tools">            
                  <div class="flex-item">
                    <el-text size="small">Min</el-text>
                    <el-input-number v-model="valRange[0]" :max="valRange[1]"></el-input-number>
                  </div>

                  <div class="flex-item">
                      <el-text size="small">offset</el-text>
                      <el-input-number v-model="valOffset" :max="valRange[1]" :min="valRange[0]"></el-input-number>
                  </div>

                  <div class="flex-item">
                    <el-text size="small">Max</el-text>
                    <el-input-number v-model="valRange[1]" :min="valRange[0]"></el-input-number>
                  </div>
                </div>
          </div>

          <div class="common-end">
            <h3>Memo for this Node</h3>
            <el-input type="textarea"
                  id="memo" 
                  v-model="memo"
                  placeholder="(Optional) Further information about this node..."></el-input>

            <div class="control-tools">
              <el-button @click="save">Save</el-button>
              <el-button @click="cancel">Cancel</el-button>
            </div>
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
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 30px;
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  max-width: 800px;
  margin: 0 auto;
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

/* Section Styling */
.basic-tools, .common-end, .node-options > div {
  background: white;
  padding: 24px;
  border-radius: 12px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.basic-tools:hover, .common-end:hover, .node-options > div:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  transform: translateY(-2px);
}

/* Headers */
h3 {
  color: #2c3e50;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 3px solid #667eea;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.range-tools{
    display: flex;
    align-items: center;
    justify-content: left;
    gap: 12px;
    padding: 16px;
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(240, 147, 251, 0.2);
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
  color: #667eea;
  margin-bottom: 8px;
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
  border: 2px solid #e0e7ff;
  border-radius: 20px;
  align-items: center;
  padding: 16px;
  align-content: space-evenly;
  justify-content: left;
  flex-wrap: wrap;
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.05);
  min-height: 80px;
  transition: all 0.3s ease;
}

.category-tools:hover {
  border-color: #c7d2fe;
  box-shadow: 0 4px 12px rgba(252, 182, 159, 0.3);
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

.control-tools .el-button {
  padding: 12px 32px;
  border-radius: 8px;
  font-weight: 600;
  transition: all 0.3s ease;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-size: 13px;
}

.control-tools .el-button:first-child {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.control-tools .el-button:first-child:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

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
