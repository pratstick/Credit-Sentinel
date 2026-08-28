package com.tvs.sentinel.graph;

import java.util.List;
import java.util.Map;

public record GraphDto(
    String rootId,
    List<GraphNodeDto> nodes,
    List<GraphEdgeDto> edges
) {
    public record GraphNodeDto(
        String id,
        String label,
        String type,
        String name,
        String riskTier,
        Map<String, Object> properties
    ) {}

    public record GraphEdgeDto(
        String id,
        String source,
        String target,
        String type,
        String label
    ) {}
}
