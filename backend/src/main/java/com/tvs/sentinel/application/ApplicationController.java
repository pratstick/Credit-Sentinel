package com.tvs.sentinel.application;

import com.tvs.sentinel.domain.ApplicationEntity;
import com.tvs.sentinel.domain.RiskDecisionEntity;
import com.tvs.sentinel.repository.ApplicationRepository;
import com.tvs.sentinel.repository.RiskDecisionRepository;
import com.tvs.sentinel.risk.UnifiedRiskEngine;
import com.tvs.sentinel.risk.UnifiedRiskEvaluation;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/applications")
public class ApplicationController {

    private final ApplicationRepository applicationRepository;
    private final RiskDecisionRepository decisionRepository;
    private final UnifiedRiskEngine riskEngine;

    public ApplicationController(
            ApplicationRepository applicationRepository,
            RiskDecisionRepository decisionRepository,
            UnifiedRiskEngine riskEngine) {
        this.applicationRepository = applicationRepository;
        this.decisionRepository = decisionRepository;
        this.riskEngine = riskEngine;
    }

    @GetMapping
    @Transactional(readOnly = true)
    public List<ApplicationDto> listApplications(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "100") int size,
            @RequestParam(defaultValue = "risk") String sort) {
        if ("created".equalsIgnoreCase(sort)) {
            return applicationRepository.findAll(PageRequest.of(page, size, Sort.by(Sort.Direction.DESC, "createdAt")))
                    .stream()
                    .map(this::toDto)
                    .collect(Collectors.toList());
        }
        return applicationRepository.findAllOrderByRiskScoreDesc(PageRequest.of(page, size))
                .stream()
                .map(this::toDto)
                .collect(Collectors.toList());
    }

    @GetMapping("/{applicationId}")
    @Transactional(readOnly = true)
    public ApplicationDto getApplication(@PathVariable String applicationId) {
        ApplicationEntity app = applicationRepository.findById(applicationId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Application not found: " + applicationId));
        return toDto(app);
    }

    @PostMapping("/{applicationId}/evaluate")
    @ResponseStatus(HttpStatus.OK)
    public UnifiedRiskEvaluation evaluateApplication(@PathVariable String applicationId) {
        return riskEngine.evaluate(applicationId);
    }

    private ApplicationDto toDto(ApplicationEntity app) {
        Optional<RiskDecisionEntity> latestDecision = decisionRepository.findFirstByApplication_ApplicationIdOrderByCreatedAtDesc(app.getApplicationId());

        String customerName = app.getCustomer() != null
                ? (app.getCustomer().getFirstName() + " " + app.getCustomer().getLastName()).trim()
                : "Unknown";
        String dealerName = app.getDealer() != null ? app.getDealer().getDealerName() : "Unknown";
        String pincode = app.getLocation() != null ? app.getLocation().getPincode() : "";

        return new ApplicationDto(
                app.getApplicationId(),
                app.getCustomer() != null ? app.getCustomer().getCustomerId() : null,
                customerName,
                app.getDealer() != null ? app.getDealer().getDealerId() : null,
                dealerName,
                app.getDevice() != null ? app.getDevice().getDeviceId() : null,
                app.getMobile() != null ? app.getMobile().getMobileId() : null,
                app.getBankAccount() != null ? app.getBankAccount().getAccountId() : null,
                app.getLocation() != null ? app.getLocation().getLocationId() : null,
                pincode,
                app.getLoanType(),
                app.getRequestedAmount(),
                app.getTenureMonths(),
                app.getApplicationStatus(),
                app.getCreatedAt(),
                latestDecision.map(RiskDecisionEntity::getRiskScore).orElse(null),
                latestDecision.map(RiskDecisionEntity::getRiskLevel).orElse(null),
                latestDecision.map(RiskDecisionEntity::getDecision).orElse(null)
        );
    }
}
