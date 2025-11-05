/**
 * Mock Discovery Results for Algorithm Comparison
 * 
 * TODO API: Replace with actual endpoints:
 * - POST /api/discovery/run - Run discovery algorithm
 * - GET /api/discovery/results/:id - Get discovery results
 * - POST /api/discovery/compare - Compare multiple results
 */

// Mock discovered edges from different algorithms
export const mockDiscoveryResults = {
  'PCMCI': {
    algorithm: 'PCMCI',
    timestamp: '2025-11-05T10:30:00Z',
    status: 'completed',
    metrics: {
      f1_score: 0.85,
      precision: 0.88,
      recall: 0.82,
      sid: 12.5,
      runtime: 45.3 // seconds
    },
    edges: [
      { from: 'A', to: 'B', lag: 1, weight: 0.75, confidence: 0.92 },
      { from: 'A', to: 'C', lag: 2, weight: 0.68, confidence: 0.87 },
      { from: 'B', to: 'D', lag: 1, weight: 0.82, confidence: 0.95 },
      { from: 'C', to: 'D', lag: 1, weight: 0.71, confidence: 0.89 },
      { from: 'D', to: 'A', lag: 2, weight: 0.65, confidence: 0.85 }
    ],
    parameters: {
      tau_max: 3,
      pc_alpha: 0.05,
      independence_test: 'parcorr'
    }
  },
  
  'DYNOTEARS': {
    algorithm: 'DYNOTEARS',
    timestamp: '2025-11-05T10:32:00Z',
    status: 'completed',
    metrics: {
      f1_score: 0.78,
      precision: 0.83,
      recall: 0.74,
      sid: 8.2,
      runtime: 62.7
    },
    edges: [
      { from: 'A', to: 'B', lag: 1, weight: 0.72, confidence: 0.88 },
      { from: 'A', to: 'C', lag: 1, weight: 0.59, confidence: 0.81 }, // Different lag than PCMCI
      { from: 'B', to: 'D', lag: 1, weight: 0.79, confidence: 0.91 },
      { from: 'C', to: 'D', lag: 2, weight: 0.68, confidence: 0.86 }, // Different lag
      { from: 'B', to: 'C', lag: 1, weight: 0.55, confidence: 0.79 }  // Extra edge
    ],
    parameters: {
      lambda_w: 0.01,
      lambda_a: 0.01,
      max_iter: 100
    }
  },
  
  'VarLiNGAM': {
    algorithm: 'VarLiNGAM',
    timestamp: '2025-11-05T10:35:00Z',
    status: 'completed',
    metrics: {
      f1_score: 0.81,
      precision: 0.85,
      recall: 0.77,
      sid: 10.8,
      runtime: 38.5
    },
    edges: [
      { from: 'A', to: 'B', lag: 1, weight: 0.78, confidence: 0.90 },
      { from: 'A', to: 'C', lag: 2, weight: 0.70, confidence: 0.88 },
      { from: 'B', to: 'D', lag: 1, weight: 0.85, confidence: 0.93 },
      { from: 'C', to: 'D', lag: 1, weight: 0.73, confidence: 0.87 },
      { from: 'A', to: 'D', lag: 3, weight: 0.62, confidence: 0.82 }  // Extra edge
    ],
    parameters: {
      lags: [1, 2, 3],
      prune: true
    }
  },
  
  'TCDF': {
    algorithm: 'TCDF',
    timestamp: '2025-11-05T10:38:00Z',
    status: 'completed',
    metrics: {
      f1_score: 0.73,
      precision: 0.79,
      recall: 0.68,
      sid: 15.3,
      runtime: 125.4
    },
    edges: [
      { from: 'A', to: 'B', lag: 1, weight: 0.69, confidence: 0.84 },
      { from: 'B', to: 'D', lag: 1, weight: 0.76, confidence: 0.89 },
      { from: 'C', to: 'D', lag: 1, weight: 0.68, confidence: 0.85 },
      { from: 'D', to: 'A', lag: 1, weight: 0.61, confidence: 0.80 }  // Different lag
    ],
    parameters: {
      epochs: 1000,
      kernel_size: 4,
      hidden_layers: 1
    }
  },
  
  'NGM': {
    algorithm: 'NGM',
    timestamp: '2025-11-05T10:40:00Z',
    status: 'completed',
    metrics: {
      f1_score: 0.76,
      precision: 0.81,
      recall: 0.72,
      sid: 11.7,
      runtime: 98.2
    },
    edges: [
      { from: 'A', to: 'B', lag: 1, weight: 0.74, confidence: 0.87 },
      { from: 'A', to: 'C', lag: 2, weight: 0.66, confidence: 0.83 },
      { from: 'B', to: 'D', lag: 1, weight: 0.81, confidence: 0.92 },
      { from: 'C', to: 'B', lag: 1, weight: 0.58, confidence: 0.78 }  // Extra edge
    ],
    parameters: {
      hidden_dim: 32,
      num_layers: 2
    }
  },
  
  'CUTS+': {
    algorithm: 'CUTS+',
    timestamp: '2025-11-05T10:42:00Z',
    status: 'completed',
    metrics: {
      f1_score: 0.80,
      precision: 0.84,
      recall: 0.76,
      sid: 9.5,
      runtime: 71.8
    },
    edges: [
      { from: 'A', to: 'B', lag: 1, weight: 0.77, confidence: 0.91 },
      { from: 'A', to: 'C', lag: 2, weight: 0.72, confidence: 0.89 },
      { from: 'B', to: 'D', lag: 1, weight: 0.83, confidence: 0.94 },
      { from: 'C', to: 'D', lag: 1, weight: 0.69, confidence: 0.86 },
      { from: 'D', to: 'A', lag: 2, weight: 0.67, confidence: 0.84 }
    ],
    parameters: {
      cutoff: 0.1,
      max_lag: 3
    }
  }
};

// Mock "ground truth" expert graph for comparison
export const expertGraph = {
  name: 'Expert Graph',
  timestamp: '2025-11-05T09:00:00Z',
  edges: [
    { from: 'A', to: 'B', lag: 1, weight: 1.0, type: 'expert' },
    { from: 'A', to: 'C', lag: 2, weight: 1.0, type: 'expert' },
    { from: 'B', to: 'D', lag: 1, weight: 1.0, type: 'expert' },
    { from: 'C', to: 'D', lag: 1, weight: 1.0, type: 'expert' },
    { from: 'D', to: 'A', lag: 2, weight: 1.0, type: 'expert' }
  ]
};

/**
 * Get discovery results for a specific algorithm
 * TODO API: GET /api/discovery/results/:algorithm
 */
export function getDiscoveryResults(algorithm) {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(mockDiscoveryResults[algorithm] || null);
    }, 500); // Simulate network delay
  });
}

/**
 * Get all available discovery results
 * TODO API: GET /api/discovery/results
 */
export function getAllDiscoveryResults() {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(Object.values(mockDiscoveryResults));
    }, 500);
  });
}

/**
 * Run discovery algorithm on current graph
 * TODO API: POST /api/discovery/run
 * Expected request: { graph_id, algorithm, parameters }
 * Expected response: { job_id, status }
 */
export function runDiscoveryAlgorithm(algorithm) {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        job_id: `job_${Date.now()}`,
        algorithm,
        status: 'running',
        message: `${algorithm} discovery started`
      });
    }, 300);
  });
}

/**
 * Compare edges between expert and discovered graphs
 */
export function compareGraphs(expertEdges, discoveredEdges) {
  const expert = new Set(expertEdges.map(e => `${e.from}-${e.to}-${e.lag}`));
  const discovered = new Set(discoveredEdges.map(e => `${e.from}-${e.to}-${e.lag}`));
  
  const matches = [];
  const missing = [];
  const extra = [];
  const lagMismatch = [];
  
  // Find matches and missing
  expertEdges.forEach(edge => {
    const key = `${edge.from}-${edge.to}-${edge.lag}`;
    if (discovered.has(key)) {
      matches.push({ ...edge, status: 'match' });
    } else {
      // Check if edge exists with different lag
      const existsDifferentLag = discoveredEdges.some(
        d => d.from === edge.from && d.to === edge.to && d.lag !== edge.lag
      );
      if (existsDifferentLag) {
        lagMismatch.push({ ...edge, status: 'lag_mismatch' });
      } else {
        missing.push({ ...edge, status: 'missing' });
      }
    }
  });
  
  // Find extra edges
  discoveredEdges.forEach(edge => {
    const key = `${edge.from}-${edge.to}-${edge.lag}`;
    if (!expert.has(key)) {
      const existsInExpert = expertEdges.some(
        e => e.from === edge.from && e.to === edge.to
      );
      if (!existsInExpert) {
        extra.push({ ...edge, status: 'extra' });
      }
    }
  });
  
  return {
    matches,
    missing,
    extra,
    lagMismatch,
    summary: {
      total_expert: expertEdges.length,
      total_discovered: discoveredEdges.length,
      matches: matches.length,
      missing: missing.length,
      extra: extra.length,
      lag_mismatch: lagMismatch.length
    }
  };
}

/**
 * Calculate aggregate metrics across all algorithms
 */
export function getAggregateMetrics() {
  const algorithms = Object.values(mockDiscoveryResults);
  
  return {
    algorithms: algorithms.map(a => a.algorithm),
    f1_scores: algorithms.map(a => a.metrics.f1_score),
    precisions: algorithms.map(a => a.metrics.precision),
    recalls: algorithms.map(a => a.metrics.recall),
    sids: algorithms.map(a => a.metrics.sid),
    runtimes: algorithms.map(a => a.metrics.runtime)
  };
}

