package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.FraudRingEntity;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface FraudRingRepository extends JpaRepository<FraudRingEntity, String> {
    List<FraudRingEntity> findByPatternType(String patternType);
}

