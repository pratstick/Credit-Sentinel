package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.RiskDecisionEntity;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface RiskDecisionRepository extends JpaRepository<RiskDecisionEntity, String> {
    Optional<RiskDecisionEntity> findByApplication_ApplicationId(String applicationId);
    List<RiskDecisionEntity> findByRiskLevel(String riskLevel);
    List<RiskDecisionEntity> findByDecision(String decision);
}

