package com.tvs.sentinel.graph;

import com.tvs.sentinel.domain.FraudRingEntity;
import com.tvs.sentinel.domain.FraudRingMemberEntity;
import com.tvs.sentinel.repository.FraudRingMemberRepository;
import com.tvs.sentinel.repository.FraudRingRepository;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.neo4j.driver.types.Node;
import org.neo4j.driver.types.Relationship;
import org.springframework.data.neo4j.core.Neo4jClient;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/graph")
public class GraphNeighborhoodController {

    private final Neo4jClient neo4jClient;
    private final FraudRingRepository fraudRingRepository;
    private final FraudRingMemberRepository fraudRingMemberRepository;

    public GraphNeighborhoodController(
            Neo4jClient neo4jClient,
            FraudRingRepository fraudRingRepository,
            FraudRingMemberRepository fraudRingMemberRepository) {
        this.neo4jClient = neo4jClient;
        this.fraudRingRepository = fraudRingRepository;
        this.fraudRingMemberRepository = fraudRingMemberRepository;
    }

    @GetMapping("/neighborhood/{entityType}/{id}")
    public GraphDto getNeighborhood(
            @PathVariable String entityType,
            @PathVariable String id,
            @RequestParam(defaultValue = "2") int hops) {

        int maxHops = Math.min(Math.max(1, hops), 3);
        String label = capitalize(entityType);
        String idProp = getIdPropertyName(label);

        String cypher = String.format(
                "MATCH (root:%s {%s: $id}) " +
                "CALL { " +
                "  WITH root " +
                "  MATCH path = (root)-[*1..%d]-(other) " +
                "  RETURN nodes(path) AS pNodes, relationships(path) AS pRels " +
                "  LIMIT 150 " +
                "} " +
                "RETURN pNodes, pRels",
                label, idProp, maxHops
        );

        Map<String, GraphDto.GraphNodeDto> nodeMap = new HashMap<>();
        Map<String, String> elementIdToEntityId = new HashMap<>();
        Map<String, GraphDto.GraphEdgeDto> edgeMap = new HashMap<>();

        try {
            neo4jClient.query(cypher)
                    .bind(id).to("id")
                    .fetch()
                    .all()
                    .forEach(row -> {
                        Object rawNodes = row.get("pNodes");
                        Object rawRels = row.get("pRels");

                        if (rawNodes instanceof List<?> list) {
                            for (Object o : list) {
                                if (o instanceof Node node) {
                                    GraphDto.GraphNodeDto dto = toNodeDto(node);
                                    nodeMap.put(dto.id(), dto);
                                    elementIdToEntityId.put(node.elementId(), dto.id());
                                }
                            }
                        }

                        if (rawRels instanceof List<?> list) {
                            for (Object o : list) {
                                if (o instanceof Relationship rel) {
                                    GraphDto.GraphEdgeDto dto = toEdgeDto(rel, elementIdToEntityId);
                                    if (dto != null) {
                                        edgeMap.put(dto.id(), dto);
                                    }
                                }
                            }
                        }
                    });
        } catch (Exception e) {
            // Fallback for isolated single-node graph if traversal query returns empty
        }

        // If root node wasn't included, add fallback single root node
        if (!nodeMap.containsKey(id)) {
            nodeMap.put(id, new GraphDto.GraphNodeDto(id, id, label, id, "LOW", Map.of()));
        }

        return new GraphDto(id, new ArrayList<>(nodeMap.values()), new ArrayList<>(edgeMap.values()));
    }

    @GetMapping("/fraud-rings")
    public List<FraudRingEntity> listFraudRings() {
        return fraudRingRepository.findAll();
    }

    @GetMapping("/fraud-rings/{ringId}")
    public Map<String, Object> getFraudRingDetails(@PathVariable String ringId) {
        FraudRingEntity ring = fraudRingRepository.findById(ringId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Fraud ring not found: " + ringId));

        List<FraudRingMemberEntity> members = fraudRingMemberRepository.findByRingId(ringId);

        Map<String, Object> response = new HashMap<>();
        response.put("ring", ring);
        response.put("memberCount", members.size());
        response.put("members", members);
        return response;
    }

    private GraphDto.GraphNodeDto toNodeDto(Node node) {
        String primaryLabel = node.labels().iterator().hasNext() ? node.labels().iterator().next() : "Entity";
        String idProp = getIdPropertyName(primaryLabel);
        String entityId = node.containsKey(idProp) ? node.get(idProp).asString() : String.valueOf(node.elementId());
        String name = entityId;
        String riskTier = "LOW";

        if (node.containsKey("riskTier")) {
            riskTier = node.get("riskTier").asString();
        } else if (node.containsKey("loanType")) {
            name = entityId + " (" + node.get("loanType").asString() + ")";
        }

        Map<String, Object> props = new HashMap<>(node.asMap());
        return new GraphDto.GraphNodeDto(entityId, name, primaryLabel, name, riskTier, props);
    }

    private GraphDto.GraphEdgeDto toEdgeDto(Relationship rel, Map<String, String> elementIdMap) {
        String edgeId = String.valueOf(rel.elementId());
        String type = rel.type();
        String startId = elementIdMap.getOrDefault(rel.startNodeElementId(), rel.startNodeElementId());
        String endId = elementIdMap.getOrDefault(rel.endNodeElementId(), rel.endNodeElementId());

        return new GraphDto.GraphEdgeDto(edgeId, startId, endId, type, type);
    }

    private String capitalize(String str) {
        if (str == null || str.isEmpty()) return "Application";
        String lower = str.toLowerCase();
        return switch (lower) {
            case "customer", "customers" -> "Customer";
            case "device", "devices" -> "Device";
            case "mobile", "mobiles" -> "Mobile";
            case "bankaccount", "bank_account", "account", "accounts" -> "BankAccount";
            case "dealer", "dealers" -> "Dealer";
            case "location", "locations" -> "Location";
            default -> "Application";
        };
    }

    private String getIdPropertyName(String label) {
        return switch (label) {
            case "Customer" -> "customerId";
            case "Device" -> "deviceId";
            case "Mobile" -> "mobileId";
            case "BankAccount" -> "accountId";
            case "Dealer" -> "dealerId";
            case "Location" -> "locationId";
            default -> "applicationId";
        };
    }
}
