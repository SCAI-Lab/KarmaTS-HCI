# KarmaTS Implementation Plan

## 📊 Gap Analysis: KarmaTS Features vs. Current Implementation

**Date**: November 5, 2025  
**Status**: Planning Phase

---

## ✅ Currently Implemented

- [x] Node editor (continuous/binary/categorical types, ranges, categorical values, memos)
- [x] Edge editor (lag, direction, various mapping types)
- [x] Graph visualization (vis-network)
- [x] Basic simulation (run & plot)
- [x] Lag filtering
- [x] Load/upload graphs
- [x] Edit mode toggle
- [x] Dashboard layout with sidebar navigation
- [x] Modern UI styling with gradient themes

---

## ❌ Missing Features (Prioritized)

### **CRITICAL - Core Workflow**

#### 1. **Algorithm Integration & Discovery Results** 🔴 (TODO API)
**Missing entirely - this is the core "compare" step in the loop**

**What's needed:**
- Import discovery outputs from algorithms:
  - PCMCI
  - DYNOTEARS
  - VarLiNGAM
  - TCDF
  - NGM
  - CUTS+
- Overlay discovered graphs on expert graph
- Side-by-side comparison view
- Highlight differences (missing edges, extra edges, lag mismatches)
- **Metrics display**: F1 score, SID (Structural Intervention Distance)
- Accept/reject discovered edges (mixed-initiative)

**Implementation approach:**
- Create mock JSON responses for discovery results
- Build comparison visualization component
- Implement diff highlighting logic
- Add reconciliation UI controls
- Mark API integration points as TODO

---

#### 2. **Functional Templates Selector** 🟡 (Mock with JSON)
**Node/Edge need to specify which functional to use**

**What's needed:**
- **Parameterized rules:**
  - Thresholding
  - Linear transforms
  - Simple non-linear functions
- **Neural templates:**
  - MLP-based
  - GRU-based
  - VAE-based
- Default "naive" mappings
- UI: Dropdown in node/edge editor

**Implementation approach:**
- Add functional selector to NodeEditor.vue
- Add functional selector to EdgeEditor.vue
- Create static JSON with available functionals
- Store selection in node/edge data model

---

#### 3. **Distribution & Prior Selector** 🟡 (Mock with JSON)
**The "Advanced" settings mentioned in rebuttal**

**What's needed:**
- Per-node noise/uncertainty configuration
- Distribution types (Gaussian, Uniform, Exponential, etc.)
- Prior parameters (mean, std, bounds, etc.)
- UI: "Advanced Settings" expandable section in node editor

**Implementation approach:**
- Add collapsible "Advanced Settings" section to NodeEditor
- Build distribution type selector
- Add parameter inputs based on distribution type
- Mock distribution library with static JSON

---

### **HIGH PRIORITY - Workflow Enhancement**

#### 4. **Dataset Export/Download** 🟢 (Frontend)
**One-click synthesis should download data**

**What's needed:**
- Export simulated data as CSV/JSON
- Configuration options (format, precision)
- Metadata export (graph structure, parameters)
- Graph structure export

**Implementation approach:**
- Add export buttons to simulation view
- Implement CSV/JSON serialization
- Add format selector modal
- Include metadata in exports

---

#### 5. **Benchmarking Harness** 🟡 (Mock with JSON, TODO API)
**Systematic evaluation framework**

**What's needed:**
- Configuration panel for benchmark factors:
  - Time-series length
  - Topology (Star/Tree/Cycle)
  - Edge density (ENR)
  - Max lag
  - Latent variable rate
  - Number of nodes
- Run benchmark suite
- Results visualization (F1 with error bands, SID charts)
- Algorithm comparison table

**Implementation approach:**
- Create new "Benchmarking" view in dashboard
- Build configuration form with all factors
- Mock benchmark results with static JSON
- Create visualization components (error bars, comparison tables)
- Mark backend execution as TODO API

---

#### 6. **Mixed-Initiative Reconciliation View** 🟡 (Mock + Frontend)
**The "compare → revise" step**

**What's needed:**
- Split view: Expert graph vs. Discovered graph
- Edge-by-edge reconciliation:
  - Accept discovered edge
  - Reject discovered edge
  - Adjust lag/parameters
- Diff highlighting (green=match, red=conflict, yellow=new)
- Batch accept/reject
- Merge strategies

**Implementation approach:**
- Create ReconciliationView component
- Implement split-pane graph comparison
- Build edge diff logic
- Add accept/reject/merge controls
- Store reconciliation decisions

---

### **MEDIUM PRIORITY - Collaboration**

#### 7. **Versioning & Change Tracking** 🟡 (Mock with JSON, TODO API)

**What's needed:**
- History/timeline of graph edits
- Commit messages for changes
- Diff between versions
- Rollback functionality
- Branch/fork graphs
- Visual timeline

**Implementation approach:**
- Create version history component
- Track changes in data model
- Build diff viewer
- Implement rollback UI
- Mock version storage with localStorage + JSON

---

#### 8. **Multi-User Collaboration** 🔴 (TODO API)

**What's needed:**
- Real-time collaborative editing
- User presence indicators
- Comment threads on nodes/edges
- Permissions & roles
- Conflict resolution

**Implementation approach:**
- Design collaboration UI components
- Mock user presence with static data
- Build commenting system UI
- Mark real-time sync as TODO API (WebSocket/SSE)

---

### **LOW PRIORITY - Polish**

#### 9. **Graph Template Library** 🟡 (Mock with JSON)

**What's needed:**
- Pre-built topology templates:
  - Star
  - Tree
  - Cycle
  - Random
  - Grid
  - Scale-free
- Quick-start graphs
- Domain-specific templates (fMRI, finance, climate, etc.)
- Template preview thumbnails

**Implementation approach:**
- Create template gallery modal
- Build static JSON library of templates
- Add template preview component
- Implement "Load from Template" flow

---

#### 10. **Advanced Graph Operations** 🟢 (Frontend)

**What's needed:**
- Subgraph selection & extraction
- Graph statistics display:
  - Density
  - Diameter
  - Average path length
  - Clustering coefficient
  - In/out degree distribution
- Intervention simulation (do-calculus)
- Path analysis tools
- Cycle detection

**Implementation approach:**
- Add graph statistics panel to Overview
- Implement graph algorithms (NetworkX-style in JS)
- Build intervention simulator UI
- Create path analyzer component

---

## 🎯 Implementation Phases

### **Phase 1: Core Discovery Loop** (Most Important)
**Goal**: Complete the "edit → fit → simulate → **compare** → revise" loop

1. ✅ Algorithm integration mock UI
2. ✅ Discovery results comparison view
3. ✅ Reconciliation interface
4. ✅ F1 & SID metrics display

**Estimated effort**: 3-4 days

---

### **Phase 2: Configuration & Templates**
**Goal**: Enable full node/edge functional configuration

5. ✅ Functional template selector
6. ✅ Distribution/prior selector (Advanced settings)
7. ✅ Dataset export functionality
8. ✅ Graph template library

**Estimated effort**: 2-3 days

---

### **Phase 3: Evaluation & Benchmarking**
**Goal**: Systematic algorithm evaluation

9. ✅ Benchmarking harness UI
10. ✅ Metrics visualization (F1 error bands, SID charts)
11. ✅ Algorithm comparison tables
12. ✅ Results export

**Estimated effort**: 2-3 days

---

### **Phase 4: Collaboration & Versioning**
**Goal**: Multi-user workflow support

13. ✅ Version history UI
14. ✅ Change tracking & diff viewer
15. ✅ Rollback functionality
16. ✅ Collaboration UI components (mock)

**Estimated effort**: 2-3 days

---

### **Phase 5: Advanced Features & Polish**
**Goal**: Power user features and UX refinement

17. ✅ Advanced graph operations
18. ✅ Intervention simulator
19. ✅ Path analysis
20. ✅ Graph statistics dashboard

**Estimated effort**: 2-3 days

---

## 🏷️ Legend

- 🔴 **TODO API**: Requires backend implementation, currently non-functional
- 🟡 **Mock with JSON**: Uses static JSON, functional UI but fake data
- 🟢 **Frontend**: Can be fully implemented client-side
- ✅ **Done**: Already implemented

---

## 📝 Notes

### Mock Data Strategy
For features requiring API integration:
1. Create realistic static JSON responses
2. Store in `/src/mocks/` directory
3. Add clear comments: `// TODO API: Replace with actual endpoint`
4. Use conditional logic: `const USE_MOCK = true` for easy switching

### API Integration Points
Mark all API TODOs with consistent format:
```javascript
// TODO API: POST /api/discovery/run
// Expected request: { graph_id, algorithm, params }
// Expected response: { edges, metrics: { f1, sid } }
```

### Testing Approach
- Manual testing for UI components
- Mock data should cover edge cases
- Document expected API contracts

---

## 🚀 Next Steps

**Immediate Priority**: Start with Phase 1, Feature #1 (Algorithm Integration)

**Rationale**: This is the most critical missing piece that differentiates KarmaTS from other tools. The entire "compare → revise" workflow depends on it.

**First Task**: 
1. Create discovery comparison view component
2. Build mock JSON for algorithm outputs
3. Implement side-by-side graph visualization
4. Add diff highlighting

---

## 📚 References

- Paper summary: Core features from KarmaTS paper + rebuttal
- Current implementation: `/Interface/dgcm-agent/src/`
- Dashboard: `App.vue`
- Editors: `NodeEditor.vue`, `EdgeEditor.vue`

