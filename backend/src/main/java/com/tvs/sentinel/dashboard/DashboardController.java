package com.tvs.sentinel.dashboard;

import com.tvs.sentinel.domain.AlertEntity;
import com.tvs.sentinel.domain.FraudRingEntity;
import com.tvs.sentinel.domain.RiskDecisionEntity;
import com.tvs.sentinel.ml.MlServiceClient;
import com.tvs.sentinel.repository.AlertRepository;
import com.tvs.sentinel.repository.ApplicationRepository;
import com.tvs.sentinel.repository.FraudRingRepository;
import com.tvs.sentinel.repository.RiskDecisionRepository;
import java.math.BigDecimal;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/dashboard")
public class DashboardController {

    private final ApplicationRepository applicationRepository;
    private final RiskDecisionRepository decisionRepository;
    private final AlertRepository alertRepository;
    private final FraudRingRepository fraudRingRepository;
    private final MlServiceClient mlServiceClient;

    public DashboardController(
            ApplicationRepository applicationRepository,
            RiskDecisionRepository decisionRepository,
            AlertRepository alertRepository,
            FraudRingRepository fraudRingRepository,
            MlServiceClient mlServiceClient) {
        this.applicationRepository = applicationRepository;
        this.decisionRepository = decisionRepository;
        this.alertRepository = alertRepository;
        this.fraudRingRepository = fraudRingRepository;
        this.mlServiceClient = mlServiceClient;
    }

    @GetMapping("/summary")
    @Transactional(readOnly = true)
    public Map<String, Object> getDashboardSummary() {
        long totalApplications = applicationRepository.count();
        List<FraudRingEntity> rings = fraudRingRepository.findAll();
        long activeFraudRings = rings.size();

        BigDecimal totalExposure = rings.stream()
                .map(r -> r.getEstimatedExposure() != null ? r.getEstimatedExposure() : BigDecimal.ZERO)
                .reduce(BigDecimal.ZERO, BigDecimal::add);

        long totalAlerts = alertRepository.count();
        long openAlerts = alertRepository.findAll().stream()
                .filter(a -> "OPEN".equalsIgnoreCase(a.getStatus()))
                .count();

        List<RiskDecisionEntity> decisions = decisionRepository.findAll();
        long highRiskCount = decisions.stream().filter(d -> "HIGH".equalsIgnoreCase(d.getRiskLevel())).count();
        long mediumRiskCount = decisions.stream().filter(d -> "MEDIUM".equalsIgnoreCase(d.getRiskLevel())).count();
        long lowRiskCount = decisions.stream().filter(d -> "LOW".equalsIgnoreCase(d.getRiskLevel())).count();

        List<AlertEntity> recentAlerts = alertRepository.findAll(
                PageRequest.of(0, 5, Sort.by(Sort.Direction.DESC, "createdAt"))
        ).getContent();

        Map<String, Object> mlMetrics = mlServiceClient.getMetrics();

        Map<String, Object> summary = new HashMap<>();
        summary.put("totalApplications", totalApplications);
        summary.put("highRiskApplications", highRiskCount);
        summary.put("mediumRiskApplications", mediumRiskCount);
        summary.put("lowRiskApplications", lowRiskCount);
        summary.put("activeFraudRings", activeFraudRings);
        summary.put("totalExposureAtRisk", totalExposure);
        summary.put("totalAlerts", totalAlerts);
        summary.put("openAlerts", openAlerts);
        summary.put("recentAlerts", recentAlerts);
        summary.put("mlMetrics", mlMetrics);
        return summary;
    }
}
