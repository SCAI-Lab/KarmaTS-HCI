import apiClient from '@/axiosConfig.js'

export const DEFAULT_DISCOVERY_ALGORITHMS = ['PCMCI', 'DYNOTEARS', 'VarLiNGAM', 'TCDF', 'NGM', 'CUTS+']

export function listGraphs() {
  return apiClient.post('/all_graphs')
}

export function createGraph(graphName) {
  return apiClient.post('/new', { graph_name: graphName })
}

export function loadGraph(graphName) {
  return apiClient.post('/load_graph', { graph_name: graphName })
}

export function uploadGraph(formData) {
  return apiClient.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export function saveGraph(graphName, graphPayload) {
  return apiClient.post('/save_graph', {
    graph_name: graphName,
    graph_payload: graphPayload
  })
}

export function exportGraph(graphName, graphPayload) {
  return apiClient.post('/export_graph', {
    graph_name: graphName,
    graph_payload: graphPayload
  })
}

export function simulateGraph(length, graphPayload) {
  return apiClient.post('/plotly', {
    len: Math.floor(length),
    graph_payload: graphPayload
  })
}

export function runDiscovery(algorithm, graphPayload, graphName) {
  return apiClient.post('/discovery/run', {
    algorithm,
    graph_name: graphName,
    graph_payload: graphPayload
  })
}

export function getDiscoveryResults(jobId) {
  return apiClient.get(`/discovery/results/${jobId}`)
}
