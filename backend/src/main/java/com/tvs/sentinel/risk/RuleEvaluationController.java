package com.tvs.sentinel.risk;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/applications")
public class RuleEvaluationController {
    private final RuleEvaluationService service;
    public RuleEvaluationController(RuleEvaluationService service) { this.service = service; }

    @PostMapping("/{applicationId}/rule-evaluation")
    @ResponseStatus(HttpStatus.OK)
    public RuleEvaluation evaluate(@PathVariable String applicationId) { return service.evaluate(applicationId); }
}
