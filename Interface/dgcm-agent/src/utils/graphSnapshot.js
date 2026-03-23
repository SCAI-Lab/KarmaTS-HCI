export function makeStandardEdgeId(from, to, lag) {
  return `O%${from}%L%${lag}%D%${to}`
}

export function deriveNodeRange(node) {
  if (!node) return [0, 1]
  if (Array.isArray(node.range) && node.range.length >= 2) return [...node.range]
  if (Array.isArray(node.typical_range) && node.typical_range.length >= 2) return [...node.typical_range]

  const distribution = node.distribution || {}
  if (distribution.type === 'uniform') {
    return [distribution.min ?? 0, distribution.max ?? 1]
  }

  const mean = distribution.mean ?? 0
  const stdDev = distribution.std_dev ?? 1
  return [mean - stdDev, mean + stdDev]
}

export function enrichEdgeWithNodeContext(edge, fromNode, toNode) {
  return {
    ...edge,
    u_range: edge.u_range || deriveNodeRange(fromNode),
    u_val_encode: edge.u_val_encode || fromNode?.val_encode || {},
    v_val_encode: edge.v_val_encode || toNode?.val_encode || {}
  }
}

export function buildGraphPayload({
  graphName,
  nodes,
  edges,
  graphMeta,
  edgeExpertMap,
  edgeConfidenceMap
}) {
  return {
    graph: {
      nodes: nodes.map(node => ({ ...node })),
      edges: edges.map(edge => ({ ...edge }))
    },
    lags: Array.from(new Set(edges.map(edge => edge.lag))).sort((a, b) => a - b),
    meta: {
      ...(graphMeta || {}),
      graph_name: graphName
    },
    edge_expert_map: { ...(edgeExpertMap || {}) },
    edge_confidence_map: { ...(edgeConfidenceMap || {}) }
  }
}
