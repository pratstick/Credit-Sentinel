package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.RiskDecisionEntity;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface RiskDecisionRepository extends JpaRepository<RiskDecisionEntity, String> {
    List<RiskDecisionEntity> findByApplication_ApplicationId(String applicationId);
    Optional<RiskDecisionEntity> findFirstByApplication_ApplicationIdOrderByCreatedAtDesc(String applicationId);
    Optional<RiskDecisionEntity> findFirstByApplication_ApplicationIdAndModelVersion(String applicationId, String modelVersion);
    List<RiskDecisionEntity> findByRiskLevel(String riskLevel);
    List<RiskDecisionEntity> findByDecision(String decision);
}
