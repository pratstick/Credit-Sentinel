package com.tvs.sentinel.risk;

import java.util.Map;
import org.springframework.data.neo4j.core.Neo4jClient;
import org.springframework.stereotype.Service;

@Service
public class GraphRuleMetricsProvider {
    private final Neo4jClient neo4j;
    private final RuleEngineProperties properties;

    public GraphRuleMetricsProvider(Neo4jClient neo4j, RuleEngineProperties properties) { this.neo4j = neo4j; this.properties = properties; }

    public RuleMetrics metricsFor(String applicationId) {
        return new RuleMetrics(
            count(applicationId, "USES_DEVICE", "Device"), count(applicationId, "OWNS_MOBILE", "Mobile"),
            count(applicationId, "DISBURSED_TO", "BankAccount"), velocity(applicationId), guarantorReach(applicationId), dealerTier(applicationId));
    }

    private int count(String applicationId, String relationship, String label) {
        String cypher = "MATCH (a:Application {applicationId: $applicationId})-[:" + relationship + "]->(entity:" + label + ")<-[:" + relationship + "]-(other:Application) WHERE other <> a RETURN count(DISTINCT other) AS value";
        return number(cypher, Map.of("applicationId", applicationId));
    }

    private int velocity(String applicationId) {
        String cypher = "MATCH (target:Application {applicationId: $applicationId})<-[:SUBMITTED]-(customer:Customer)-[:SUBMITTED]->(other:Application) WHERE other <> target AND datetime(other.createdAt) >= datetime(target.createdAt) - duration({hours: $hours}) AND datetime(other.createdAt) <= datetime(target.createdAt) RETURN count(DISTINCT other) AS value";
        return number(cypher, Map.of("applicationId", applicationId, "hours", properties.getApplicationVelocity().getWindowHours()));
    }

    private int guarantorReach(String applicationId) {
        String cypher = "MATCH (target:Application {applicationId: $applicationId})<-[:SUBMITTED]-(customer:Customer)<-[:GUARANTOR_FOR]-(guarantor:Customer)-[:GUARANTOR_FOR]->(other:Customer) WHERE other <> customer RETURN count(DISTINCT other) AS value";
        return number(cypher, Map.of("applicationId", applicationId));
    }

    private String dealerTier(String applicationId) {
        return neo4j.query("MATCH (:Application {applicationId: $applicationId})-[:FACILITATED_BY]->(dealer:Dealer) RETURN dealer.riskTier AS tier LIMIT 1")
            .bind(applicationId).to("applicationId").fetch().one().map(row -> String.valueOf(row.get("tier"))).orElse("LOW");
    }

    private int number(String cypher, Map<String, Object> parameters) {
        return neo4j.query(cypher).bindAll(parameters).fetch().one().map(row -> ((Number) row.get("value")).intValue()).orElse(0);
    }
}
