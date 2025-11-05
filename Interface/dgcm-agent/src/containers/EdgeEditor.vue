<template>
  <div>
    <div class="edge-editor-super-compact">
      <el-row :gutter="12">
        <!-- Left Column: All Settings -->
        <el-col :span="16">
          <div class="unified-section" style="max-height: 470px; overflow-y: auto; overflow-x: hidden;">
            
    <div id="basic-info">
      <div class="common-options">
        <h3>Basic Information</h3>
        <el-row :gutter="12">
          <el-col :span="12">
            <div class="form-field">
              <label>Lag</label>
              <el-input-number v-model="lag" :min="0" :step="1" size="small" :controls="false" style="width: 100%;"></el-input-number>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="form-field">
              <label>Input Length</label>
              <el-input-number v-model="input_len" :min="1" size="small" :controls="false" :disabled="!vCon" style="width: 100%;"></el-input-number>
            </div>
          </el-col>
        </el-row>
      </div>
    </div>

    <div id="comb-options">

      <div class="common-options" v-if="vCon">
        <h3>Continuous Variable Options</h3>
        <div id="scale-sign-tools" >
          <el-row>
            <el-col :span="8">
              <el-text>Effect Direction:</el-text>
            </el-col>
            <el-col :span="16">
              <el-radio-group v-model="scaleSign" size="small">
                <el-radio label="+">Positive</el-radio>
                <el-radio label="-">Negative</el-radio>
              </el-radio-group>
            </el-col>
          </el-row>
        </div>

        <div id="scale-val-tools" >
          <el-row>
            <el-col :span="8">
              <el-text>Effect Scale:</el-text>
            </el-col>
            <el-col :span="16">
              <div style="display: flex; gap: 6px;">
                <el-button @click="changeSign" size="small">
                  <el-icon>
                    <Plus v-if="scaleSign==='+'" />
                    <Minus v-if="scaleSign==='-'" />
                  </el-icon>
                </el-button>
                <el-input-number v-model="absScale" :min="0" :max="100" size="small" :controls="false" style="flex: 1;">
                </el-input-number>
              </div>
            </el-col>

          </el-row>
        </div>

        <div id="effect-mode-tools" >
          <el-row>
            <el-col :span="5">
              <el-text>Setting Mode:</el-text>
            </el-col>
            <el-col :span="19">
              <el-radio-group v-model="mode">
                <el-radio v-for="item,index in comp_opts.mode_options" :key="index" :label="item.value">
                  {{ item.text }}
                </el-radio>
              </el-radio-group>
            </el-col>
          </el-row>

        </div>

        <div id="effect-len-tools">
          <el-row>
            <el-col :span="5">
              <el-text>Effect Duration:</el-text>
            </el-col>
            <el-col :span="8">
              <el-input-number v-model="effect_len" :min="0" :max="100" controls-position="right">
              </el-input-number>
            </el-col>

          </el-row>
        </div>
      </div>

      <div class="common-options" v-if="uCatVCat">
        <h3>Options for Categorical to Categorical Edge</h3>
        <div id="mapping-tools">
          <el-row> 
            <el-col :span="8" style="justify-content: center;">{{ u }}</el-col>
            <el-col :span="2"></el-col>
            <el-col :span="11" style="justify-content: center;">{{ v }}</el-col>
          </el-row>
          <el-row v-for="(uenc, label) in uValEncode" :key="uenc">
            <el-col :span="8" style="justify-content: center;"><el-text>{{ label }}</el-text></el-col>
            <el-col :span="2" style="align-items: center; justify-content: center;"><el-icon><Right/></el-icon></el-col>
            <el-col :span="11">
              <el-select v-model="mapping[uenc]" placeholder="Select" style="width: 240px">
                <el-option v-for="(venc, label) in vValEncode" :key="venc" :label="label" :value="venc" />
              </el-select>
            </el-col>
          </el-row>
        </div>
      </div>

      <div class="common-options" v-if="uBinVCat">
        <div id="target-value-tools">
          <el-select label="Effect Mode" v-model="target_value">
            <el-option v-for="(key, value) in uValEncode" :key="value" :value="value" :label="key" />
          </el-select>
        </div>
      </div>

      <div class="common-options" v-if="uConVCat">
        <h3>Options for Mapping Continuous to Categorical</h3>
        <div class="spectrum-tools">
          <div class="flex-container">
              <el-row>
                <el-col :span="3" style="justify-content: right;"><el-text tag="b"> Start</el-text></el-col>
                <el-col :span="16" style="justify-content: center;"><el-text tag="b">Category</el-text></el-col>
                <el-col :span="5" style="justify-content: center;"><el-text tag="b"> End</el-text></el-col>
              </el-row>
              <el-row v-for="_, index in mapping" 
                      :key="index">
                <el-col :span="3" style="justify-content: right;">
                  <el-text class="mx-1" size="small">{{ index==='0'? uRange[0]: spectrum[parseInt(index)-1] }}</el-text>
                </el-col>
                
                <el-col :span="16" style="justify-content: center;">
                  <el-select v-model="mapping[index]" clearable>
                    <el-option
                      v-for="(cInd, cItem) in nonLocatedV"
                      :key="cInd"
                      :label="cItem"
                      :value="cItem"
                    />
                  </el-select>
                </el-col>

                <el-col :span="5" style="justify-content: right;
                                         align-items: center">
                  <el-dropdown v-if="parseInt(index) < Object.keys(mapping).length-1"
                    size="small"
                    split-button
                    type="primary"
                    >
                    {{ spectrum[parseInt(index)] }}

                    <template #dropdown>
                      <el-dropdown-menu>
                        <el-dropdown-item disabled>
                          <div class="slider-container">
                            <el-slider :min="parseInt(index) === 0? uRange[0]: spectrum[parseInt(index)-1]" 
                                      v-model="spectrum[parseInt(index)]" 
                                      :max="parseInt(index) === spectrum.length-1? uRange[1]: spectrum[parseInt(index)+1]"
                                      :marks="_getSeptrumSepMarkers(parseInt(index))"
                                      :step="0.01"
                              />
                          </div>
                        </el-dropdown-item>
                      </el-dropdown-menu>
                    </template>
                  </el-dropdown>
                  <el-text v-else
                    class="mx-1" 
                    size="small"
                  >
                          {{ uRange[1] }}
                  </el-text>
                </el-col>

              </el-row>  
          </div>
        </div>
      </div>

      <div class="common-options" v-if="uConVBin">
        <h3>Options for Mapping Continuous to Binary</h3>
        <div id="bounds-tools">
          <el-row>
            <el-col :span="24">Range of Activation: <b>{{ lowUp[0] }} ~ {{ lowUp[1] }}</b>  (slide to adjust)</el-col>
          </el-row>
          <el-row style="padding-left:10px; padding-right:10px;">
            <el-slider v-model="lowUp" range :step="comp_opts.lowUpStep" :min="uRange[0]" :max="uRange[1]"
                :marks="lowUpMarks" />
          </el-row>

        </div>
      </div>

      <div class="common-options" v-if="uBinVBin">
        <h3>Options for Mapping Binary to Binary</h3>
        <div id="flip-tools">
          <el-row>
            <el-col :span="8"><el-text>Opposite Trigger ?</el-text></el-col>
            <el-col :span="8">          
              <el-radio-group v-model="flip" >
                <el-radio :label="true">Yes</el-radio>
                <el-radio :label="false">No</el-radio>
              </el-radio-group>
            </el-col>
          </el-row>

        </div>
      </div>

      <div class="common-options" v-if="uCatVBin">
        <h3>Options for Mapping Categorical to Binary</h3>
        
        <div id="category-tools">
          <el-row><el-text>Please check the cateogories of <b>{{ u }}</b> that triggers  <b>{{ v }}</b></el-text></el-row>
          <el-row><el-checkbox v-for="key in Object.keys(categoryBools)" :key="key" v-model="categoryBools[key]">{{ key }}
          </el-checkbox></el-row>
        </div>
      </div>

    </div>

          </div>
        </el-col>

        <!-- Right Column: Memo + Buttons -->
        <el-col :span="8">
          <div class="unified-section">
            <div class="form-field-compact">
              <label>Memo</label>
              <el-input type="textarea" id="memo" v-model="memo" placeholder="(Optional) Info..." :rows="18" resize="none">
              </el-input>
            </div>
            <div style="margin-top: 8px; display: flex; gap: 8px;">
              <el-button @click="save" type="primary" size="default" style="flex: 1;">Save</el-button>
              <el-button @click="cancel" size="default" style="flex: 1;">Cancel</el-button>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

  </div>
</template>

<script>


export default {

  data() {
    return {
      ...this.defaultEdge(),
      comp_opts: this.defaultOptions(),
      edit_type: null,
    };
  },

  computed: {
    scale() {
      const signFactor = this.scaleSign === '+'? 1 : -1;
      return this.absScale * signFactor;
    },
    
    lowUpMarks() {
      const marks = this.uRange.reduce((acc, curr) => {
        acc[curr] = {
          label: curr.toString()
        }
        return acc;
      }, {});

      if ( this.uRange[0] < 0 ) {
        marks['0'] = {
          label: '0',
        }
      }

      return marks;
    },

    nonLocatedV() {
      let result = {};
      for (let key in this.vValEncode) {
        if (!Object.values(this.mapping).includes(key)) {
          result[key] = this.vValEncode[key];
        }
      }
      return result;
    }


  },

  methods: {
    defaultEdge() {
      return {
        // Common fields
        lag: 0,
        old_lag: 0,
        memo: '',
        u: '',
        v: '',
        is_todo: false,
        input_len: 1,

        vCon: false, // if v type is continuous
        effect_len: 1,
        absScale: 1,
        mode: 'grad', // 'value', 'add', 'diff', 'grad'
        scaleSign: '+',

        // u Cat
        uValEncode: {}, // { 'valueue-number-input encode }
        vValEncode: {}, // { same as above }


        uCatVCat: false, // categorical to categorical
        mapping: {},    // { int : int }

        uBinVCat: false, // binary to categorical
        target_value: null, 


        uRange: [-999.999, 999.999],
        uConVCat: false, // continous to categorical
        spectrum: [],    // spliter values between the range of variable u
        keysToLocate: [],

        uConVBin: false,
        lowUp: [-999.999, 999.999],  // continuous to binary
         
        uBinVBin: false, // binary to binary
        flip: false, 

        uCatVBin: false, // categorical to binary 
        category: [],    // this list whose inclusion indicates 1
        categoryBools: {}

      };
    },

    defaultOptions() {
      return {
            scale_num_input: {
              step: 0.000001
            },
            // step_options: Array.from({ length: 6 }, (_, i) => ({ text: `${(1/Math.pow(10, (i + 1))).toFixed(i + 1)}`, value: 1/Math.pow(10, (i + 1)) })),
            mode_options: [ { text: "difference", value: 'diff' }, 
                            { text: "gradient", value: 'grad' }, 
                            { text: "addition", value: 'add' }, 
                            { text: "value", value: 'value' }, ],
            sign_options: [
              { key: 0, modelValue: -1, text: '-' },
              { key: 1, modelValue: 1, text: '+' }
            ],
            lowUpStep: 0.001
        };
    },

    setData(uType, vType, dbEdge) {
      const defaults = this.defaultEdge();

      this._setEditorType(uType, vType);

      this._setEditorState(dbEdge, defaults);
    },

    setEditMode(editMode) {
      this.edit_type = editMode;
    },

    save() {
      // Emit or save the edge data as required
      this.$emit('save-edge', this._constructSavingData());
    },

    cancel() {
      this.$emit('cancel-edge')
    },


    _setEditorType(uType, vType) {
      this.vCon = false;     // line a
      this.uCatVBin = false;
      this.uBinVBin = false;
      this.uConVBin = false;
      this.uCatVCat = false;
      this.uBinVCat = false;
      this.uConVCat = false; // line b
      // line b - line a = 7 = 3**2 - 2

      if (vType === 'continuous') {
        this.vCon = true;
      }

      if (vType === 'binary') {
        if (uType === 'categorical') {
          this.uCatVBin = true;
        }
        if (uType === 'binary') {
          this.uBinVBin = true;
        }
        if (uType === 'continuous') {
          this.uConVBin = true;
        }
      }

      if (vType === 'categorical') {
        if (uType === 'categorical') {
          this.uCatVCat = true;
        }
        if (uType === 'binary') {
          this.uBinVCat = true;
        }
        if (uType === 'continuous') {
          this.uConVCat = true;
        }
        
      }
    },

    _setEditorState(dbEdge, defaults) {
      console.log(dbEdge);
        // #region basic settings
      this.u = dbEdge.from !== undefined ? dbEdge.from : defaults.from;
      this.v = dbEdge.to !== undefined ? dbEdge.to : defaults.to;
      console.log(dbEdge.lag);
      this.lag = dbEdge.lag !== undefined ? dbEdge.lag : defaults.lag;
      this.old_lag = this.lag;

      this.memo = dbEdge.memo !== undefined ? dbEdge.memo : defaults.memo;
      this.input_len = dbEdge.input_len !== undefined ? dbEdge.input_len : defaults.input_len;
      this.is_todo = dbEdge.is_todo !== undefined ? dbEdge.is_todo: defaults.is_todo;
      // #endregion

      // scale 
      // #region  vType = continuous
      const dbScale = dbEdge.scale !== undefined ? dbEdge.scale : defaults.scale;
      this.absScale = Math.abs(dbScale);
      this.scaleSign = dbScale >= 0? '+' : '-'
      this.mode = dbEdge.mode !== undefined ? dbEdge.mode : defaults.mode;
      this.effect_len = dbEdge.effect_len !== undefined ? dbEdge.effect_len : defaults.effect_len;
      // #endregion


      // u Cat: 
      this.uValEncode = dbEdge.uValEncode !== undefined ? dbEdge.uValEncode : defaults.uValEncode;
      

      // u Cat v Cat
      this.mapping = dbEdge.mapping !== undefined ? dbEdge.mapping : this._getNullMappingForU();
      console.log(this.mapping);
      

      // u Bin v Cat
      this.vValEncode = dbEdge.vValEncode !== undefined ? dbEdge.vValEncode : defaults.vValEncode;
      this.target_value = dbEdge.target_value !== undefined ? dbEdge.target_value : defaults.target_value;

      // u Con v Cat
      this.uRange = dbEdge.uRange !== undefined ? dbEdge.uRange : defaults.uRange;
      if (dbEdge.spectrum !== undefined) {
        this.spectrum = dbEdge.spectrum;
        if (dbEdge.mapping !== undefined) { 
          const vEncVal = this._reverseObject(this.vValEncode);
          this.mapping = {};
          for (let key in dbEdge.mapping) { 
            this.mapping[key] = vEncVal[dbEdge.mapping[key]];
          }
        }
      }
      else {
        console.log(this.vValEncode)
        console.log(dbEdge.vValEncode)
        this.spectrum = this._splitRangeWithBounds(this.uRange, Object.keys(this.vValEncode).length);
      }
      if (Object.keys(this.mapping).length === 0 && this.uConVCat) {
        this.mapping = this._getSepDefaultMapping(this.spectrum.length+1);
      }

      this.keysToLocate = Object.keys(this.vValEncode);
      console.log(this.spectrum);
      console.log(this.mapping);
      

      // u Con v Bin
      const up = dbEdge.up !== undefined ? dbEdge.up : defaults.lowUp[1];
      const low = dbEdge.low !== undefined ? dbEdge.low : defaults.lowUp[0];

      const upSd = this._getSmallestDecimal(up);
      const lowSd = this._getSmallestDecimal(low);
      this.comp_opts.lowUpStep = Math.min(Math.min(upSd, lowSd), this.comp_opts.lowUpStep);

      this.lowUp = [low, up]

      

      // u Bin v Bin
      this.flip = dbEdge.flip !== undefined ? dbEdge.flip : defaults.flip;

      // u Cat v Bin
      const category = dbEdge.category !== undefined ? dbEdge.category : defaults.category;
      for (let key in this.uValEncode) {
          this.categoryBools[key] = category.includes(key);
      }
    },

    _constructSavingData() { 
      const baseInfo = {
        from: this.u, 
        to: this.v,
        lag: this.lag, 
        old_lag: this.old_lag,
      }
      const attr = {
        input_len: this.input_len,
        is_todo: this.is_todo,
        memo: this.memo,
      }

      // #region long switch cases
      if (this.vCon) {
        attr.scale = this.scale;
        attr.effect_len = this.effect_len;
        attr.mode = this.mode;
        attr.effect_type = this.mode;
      }

      if (this.uCatVCat) {
        attr.mapping = this.mapping;
      }

      if (this.uBinVCat) {
        attr.target_value = this.target_value;
      }

      if (this.uConVCat) {
        attr.spectrum = this.spectrum;
        attr.mapping = this._mergeMapping();
        console.log(attr.mapping);
      } // continous to categorical

      if (this.uConVBin) {
        attr.up = this.lowUp[1];
        attr.low = this.lowUp[0];
      }
      
      if (this.uBinVBin) {
        attr.flip = this.flip;
      }

      if (this.uCatVBin) {
        attr.category = Object.keys(this.categoryBools).filter(key => this.categoryBools[key] === true);
      }
      // #endregion

      return {
        edit_type: this.edit_type,
        data: {
          ...baseInfo,
          attr: attr,
        }
      }
      
    },

    _splitRangeWithBounds(usrRange, n) {
        if (n < 0) {
          return 
        }
        const start = usrRange[0];
        const end = usrRange[usrRange.length - 1];

        const step = (end - start) / n;
        const separators = [];



        for (let i = 0; i < n - 1; i++) {
            const sep = start + step * (i+1) 
            separators.push(parseFloat(sep.toFixed(3)));
        }

        return separators;
    },
    _getSmallestDecimal(num) {
        const strNum = num.toString();
        if (!strNum.includes('.')) return 1;
        const decimalPart = strNum.split('.')[1];
        const trimmedDecimal = decimalPart.replace(/0+$/, '');
        const dp = Math.min(6,trimmedDecimal.length)
        return 1 /  Math.pow(10, dp);
    },

    _getSeptrumSepMarkers(index) {
      const start = index === 0 ? this.uRange[0] : this.spectrum[index - 1]
      const end = index === this.spectrum.length - 1 ? this.uRange[1] : this.spectrum[index + 1]
      const slicedArr = [start, end];

      const obj = slicedArr.reduce((accumulator, currentValue) => {
        accumulator[currentValue] = currentValue.toString();
        return accumulator;
      }, {});

      return obj;
    },

    _getSepDefaultMapping(len) {
      const obj = {};
      for (let i = 0; i < len; i++) {
        obj[i] = '';
      }
      return obj;
    },

    _getNullMappingForU() {
      // Create a new object with keys from the original object and values set to null
      const newObject = {};

      for (const label in this.uValEncode) {
        newObject[this.uValEncode[label]] = '';
      }

      return newObject;
    },

    _mergeMapping() {
      const mergedObject = {};

      for (let key in this.mapping) {
          mergedObject[key] = this.vValEncode[this.mapping[key]];
      }

      return mergedObject;
    },

    _reverseObject(obj) {
      const reversed = {};
      for (let key in obj) {
          reversed[obj[key]] = key;
      }
      return reversed;
    },

    changeSign() {
      this.scaleSign = this.scaleSign === '+'? '-': '+'
    }


    
  }  


}

</script>

<style scoped>
/* Main Container */
#basic-info, #comb-options, #common-end {
  background: transparent;
  padding: 0;
  border-radius: 0;
  box-shadow: none;
  margin-bottom: 16px;
  max-width: 100%;
  margin-left: 0;
  margin-right: 0;
}

/* Super Compact Edge Editor */
.edge-editor-super-compact {
  background: transparent;
  padding: 0;
}

.unified-section {
  background: white;
  padding: 10px;
  border-radius: 8px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
  height: 100%;
}

.common-options {
  background: #F8FAFB;
  padding: 8px;
  border-radius: 6px;
  margin-bottom: 6px;
  border: 1px solid #E4E9ED;
}

.form-field-compact {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 0;
}

.form-field-compact label {
  font-size: 11px;
  font-weight: 600;
  color: #4A5966;
  letter-spacing: 0.2px;
  text-transform: uppercase;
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
}

.other-options {
  display: flex;
  flex-direction: column;
}

/* Headers */
h3 {
  color: #00A19A;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 6px;
  margin-top: 0;
  padding-bottom: 4px;
  border-bottom: 2px solid #00A19A;
  letter-spacing: -0.1px;
}

/* Effect Direction and Scale Tools */
#scale-sign-tools, #scale-val-tools, #effect-mode-tools, #effect-len-tools {
  padding: 6px;
  background: #F8FAFB;
  border-radius: 6px;
  margin-bottom: 6px;
  border: 1px solid #E4E9ED;
}

/* Mapping Tools */
#mapping-tools {
  padding: 6px;
  background: #F8FAFB;
  border-radius: 6px;
  border: 1px solid #E4E9ED;
}

#mapping-tools .el-row {
  padding: 8px 0;
  border-radius: 8px;
  transition: all 0.2s ease;
}

#mapping-tools .el-row:hover {
  background: rgba(255, 255, 255, 0.5);
}

/* Spectrum Tools */
.spectrum-tools {
  padding: 20px;
  background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%);
  border-radius: 12px;
  border: 2px solid #ce93d8;
}

/* Bounds Tools */
#bounds-tools {
  padding: 20px;
  background: linear-gradient(135deg, #ede7f6 0%, #d1c4e9 100%);
  border-radius: 12px;
  border: 2px solid #b39ddb;
}

#bounds-tools b {
  color: #7e57c2;
  font-size: 16px;
}

/* Flip Tools */
#flip-tools {
  padding: 20px;
  background: linear-gradient(135deg, #fce4ec 0%, #f8bbd0 100%);
  border-radius: 12px;
  border: 2px solid #f48fb1;
}

/* Category Tools */
#category-tools {
  padding: 20px;
  background: linear-gradient(135deg, #fff9c4 0%, #fff59d 100%);
  border-radius: 12px;
  border: 2px solid #fff176;
}

#category-tools .el-checkbox {
  margin: 8px 12px;
  padding: 8px 16px;
  background: white;
  border-radius: 8px;
  transition: all 0.2s ease;
}

#category-tools .el-checkbox:hover {
  background: #fffef0;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.slider-container {
  min-width: 250px;
  margin-left: 18px;
  margin-right: 18px;
  min-height: 50px;
  padding: 12px;
  background: white;
  border-radius: 8px;
}

.flex-container {
  display: flex;
  justify-content: space-between;
  flex-direction: column;
  gap: 8px;
}

.el-text {
  align-self: center;
  justify-self: center;
  font-weight: 500;
  color: #4b5563;
}

.el-text[tag="b"] {
  font-weight: 700;
  color: #26c6da;
}

.el-col {
  display: flex;
  justify-content: left;
  align-items: center;
}

.el-row {
  margin-bottom: 20px;
}

#sign-select {
  width: 30px;
}

/* Control Tools */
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

/* Radio Group Styling */
:deep(.el-radio-group) {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

:deep(.el-radio) {
  border: 2px solid #e5e7eb;
  padding: 10px 20px;
  border-radius: 8px;
  transition: all 0.3s ease;
  background: white;
}

:deep(.el-radio:hover) {
  border-color: #00A19A;
  background: #F8FAFB;
}

:deep(.el-radio.is-checked) {
  border-color: #00A19A;
  background: linear-gradient(135deg, rgba(0, 161, 154, 0.08) 0%, rgba(0, 125, 119, 0.08) 100%);
}

/* Input Number Styling */
:deep(.el-input-number) {
  border-radius: 8px;
}

:deep(.el-input-number__wrapper) {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

:deep(.el-input-number__wrapper:hover) {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: #26c6da;
}

/* Select Styling */
:deep(.el-select) {
  border-radius: 8px;
}

:deep(.el-select__wrapper) {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

:deep(.el-select__wrapper:hover) {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: #26c6da;
}

/* Dropdown Styling */
:deep(.el-dropdown) {
  border-radius: 8px;
}

:deep(.el-button--primary.el-dropdown__caret-button) {
  background: linear-gradient(135deg, #26c6da 0%, #00acc1 100%);
  border: none;
}

/* Slider Styling */
:deep(.el-slider__runway) {
  background-color: #e0f2f1;
  height: 8px;
  border-radius: 4px;
}

:deep(.el-slider__bar) {
  background: linear-gradient(90deg, #00A19A 0%, #007D77 100%);
  height: 8px;
  border-radius: 4px;
}

:deep(.el-slider__button) {
  width: 20px;
  height: 20px;
  border: 3px solid #00A19A;
  box-shadow: 0 2px 6px rgba(0, 161, 154, 0.2);
  transition: all 0.2s ease;
}

:deep(.el-slider__button:hover) {
  transform: scale(1.2);
  box-shadow: 0 3px 10px rgba(0, 161, 154, 0.4);
}

/* Textarea Styling */
:deep(.el-textarea__inner) {
  border-radius: 8px;
  border: 2px solid #e5e7eb;
  padding: 12px;
  transition: all 0.3s ease;
}

:deep(.el-textarea__inner:focus) {
  border-color: #26c6da;
  box-shadow: 0 0 0 3px rgba(38, 198, 218, 0.1);
}

/* Icon Styling */
:deep(.el-icon) {
  transition: all 0.2s ease;
}

:deep(.el-icon:hover) {
  transform: scale(1.1);
}

/* Checkbox Styling */
:deep(.el-checkbox) {
  font-weight: 500;
}

:deep(.el-checkbox__inner) {
  border-radius: 4px;
  border-width: 2px;
  transition: all 0.2s ease;
}

:deep(.el-checkbox.is-checked .el-checkbox__inner) {
  background-color: #26c6da;
  border-color: #26c6da;
}
</style>
