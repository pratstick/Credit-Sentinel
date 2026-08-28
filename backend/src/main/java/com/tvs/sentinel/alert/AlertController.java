package com.tvs.sentinel.alert;

import com.tvs.sentinel.domain.AlertEntity;
import com.tvs.sentinel.repository.AlertRepository;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/alerts")
public class AlertController {

    private final AlertRepository alertRepository;

    public AlertController(AlertRepository alertRepository) {
        this.alertRepository = alertRepository;
    }

    @GetMapping
    public List<AlertEntity> listAlerts() {
        return alertRepository.findAll(Sort.by(Sort.Direction.DESC, "createdAt"));
    }

    @GetMapping("/{alertId}")
    public AlertEntity getAlert(@PathVariable String alertId) {
        return alertRepository.findById(alertId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Alert not found: " + alertId));
    }

    @PatchMapping("/{alertId}/status")
    public AlertEntity updateAlertStatus(
            @PathVariable String alertId,
            @RequestBody Map<String, String> payload) {
        AlertEntity alert = alertRepository.findById(alertId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Alert not found: " + alertId));

        if (payload.containsKey("status")) {
            alert.setStatus(payload.get("status"));
        }
        if (payload.containsKey("assignedTo")) {
            alert.setAssignedTo(payload.get("assignedTo"));
        }
        if (payload.containsKey("notes")) {
            alert.setNotes(payload.get("notes"));
        }
        alert.setUpdatedAt(Instant.now());
        return alertRepository.save(alert);
    }
}
