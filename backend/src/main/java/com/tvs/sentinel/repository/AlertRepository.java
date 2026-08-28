package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.AlertEntity;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface AlertRepository extends JpaRepository<AlertEntity, String> {
    List<AlertEntity> findByStatus(String status);
    List<AlertEntity> findBySeverity(String severity);
    List<AlertEntity> findByEntityTypeAndEntityId(String entityType, String entityId);
}
