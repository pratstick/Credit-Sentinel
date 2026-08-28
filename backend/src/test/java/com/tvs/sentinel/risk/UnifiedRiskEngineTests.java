package com.tvs.sentinel.risk;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.tvs.sentinel.domain.AlertEntity;
import com.tvs.sentinel.domain.ApplicationEntity;
import com.tvs.sentinel.domain.CustomerEntity;
import com.tvs.sentinel.domain.DealerEntity;
import com.tvs.sentinel.domain.DeviceEntity;
import com.tvs.sentinel.domain.MobileIdentifierEntity;
import com.tvs.sentinel.domain.RiskDecisionEntity;
import com.tvs.sentinel.ml.MlServiceClient;
import com.tvs.sentinel.repository.AlertRepository;
import com.tvs.sentinel.repository.ApplicationRepository;
import com.tvs.sentinel.repository.RiskDecisionRepository;
import java.math.BigDecimal;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class UnifiedRiskEngineTests {

    @Mock
    private ApplicationRepository applicationRepository;

    @Mock
    private RiskDecisionRepository decisionRepository;

    @Mock
    private AlertRepository alertRepository;

    @Mock
    private RuleEvaluationService ruleEvaluationService;

    @Mock
    private MlServiceClient mlServiceClient;

    private ObjectMapper objectMapper = new ObjectMapper();

    private UnifiedRiskEngine engine;

    @BeforeEach
    void setUp() {
        engine = new UnifiedRiskEngine(
                applicationRepository,
                decisionRepository,
                alertRepository,
                ruleEvaluationService,
                mlServiceClient,
                objectMapper
        );
    }

    @Test
    void testCleanApplicantApproved() {
        ApplicationEntity app = createDummyApplication("APP-CLEAN-001");
        when(applicationRepository.findById("APP-CLEAN-001")).thenReturn(Optional.of(app));
        when(ruleEvaluationService.evaluate("APP-CLEAN-001")).thenReturn(new RuleEvaluation(0, "LOW", "APPROVE", List.of()));
        when(mlServiceClient.extractFeatures(any())).thenReturn(Map.of("top_risk_factors", List.of()));
        when(mlServiceClient.scoreFeatures(any())).thenReturn(Map.of("ml_risk_score", 15, "fraud_probability", 0.10, "anomaly_score", 0.05));

        UnifiedRiskEvaluation result = engine.evaluate("APP-CLEAN-001");

        assertEquals(15, result.riskScore());
        assertEquals("LOW", result.riskLevel());
        assertEquals("APPROVE", result.decision());
        assertFalse(result.humanReadableExplanations().isEmpty());
    }

    @Test
    void testKillerDemoHighRiskEvaluationAndAlertTrigger() {
        ApplicationEntity app = createDummyApplication("APP-DEMO-001");
        when(applicationRepository.findById("APP-DEMO-001")).thenReturn(Optional.of(app));
        when(ruleEvaluationService.evaluate("APP-DEMO-001")).thenReturn(new RuleEvaluation(
                77, "HIGH", "REVIEW",
                List.of(
                        new RuleSignal("SHARED_DEVICE", 26, 5, 3, "Device is shared with other applications"),
                        new RuleSignal("HIGH_RISK_DEALER", 15, 1, 1, "Dealer has a configured high-risk tier")
                )
        ));
        when(mlServiceClient.extractFeatures(any())).thenReturn(Map.of("top_risk_factors", List.of(
                Map.of("factor", "SHARED_DEVICE", "contribution", 35)
        )));
        when(mlServiceClient.scoreFeatures(any())).thenReturn(Map.of(
                "ml_risk_score", 85,
                "fraud_probability", 0.95,
                "anomaly_score", 0.72
        ));
        when(alertRepository.findById(anyString())).thenReturn(Optional.empty());

        UnifiedRiskEvaluation result = engine.evaluate("APP-DEMO-001");

        assertTrue(result.riskScore() >= 77);
        assertEquals("HIGH", result.riskLevel());
        assertEquals("DECLINE", result.decision());
        assertEquals(2, result.ruleSignals().size());

        // Verify alert was created in repository
        ArgumentCaptor<AlertEntity> alertCaptor = ArgumentCaptor.forClass(AlertEntity.class);
        verify(alertRepository).save(alertCaptor.capture());
        AlertEntity savedAlert = alertCaptor.getValue();
        assertEquals("APP-DEMO-001", savedAlert.getEntityId());
        assertEquals("HIGH", savedAlert.getSeverity());
    }

    private ApplicationEntity createDummyApplication(String appId) {
        CustomerEntity cust = new CustomerEntity();
        cust.setCustomerId("CUST-001");
        cust.setFirstName("Rahul");
        cust.setLastName("Kumar");
        cust.setMonthlyIncome(new BigDecimal("45000"));
        cust.setEmploymentType("SALARIED");

        DealerEntity dealer = new DealerEntity();
        dealer.setDealerId("DLR-001");
        dealer.setDealerName("Alpha Motors");
        dealer.setRiskTier("HIGH");

        DeviceEntity device = new DeviceEntity();
        device.setDeviceId("DEV-001");

        MobileIdentifierEntity mobile = new MobileIdentifierEntity();
        mobile.setMobileId("MOB-001");

        ApplicationEntity app = new ApplicationEntity();
        app.setApplicationId(appId);
        app.setCustomer(cust);
        app.setDealer(dealer);
        app.setDevice(device);
        app.setMobile(mobile);
        app.setLoanType("Two-Wheeler");
        app.setRequestedAmount(new BigDecimal("120000"));
        app.setTenureMonths(24);
        return app;
    }
}
