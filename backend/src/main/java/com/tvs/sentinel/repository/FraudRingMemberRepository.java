package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.FraudRingMemberEntity;
import com.tvs.sentinel.domain.FraudRingMemberId;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface FraudRingMemberRepository extends JpaRepository<FraudRingMemberEntity, FraudRingMemberId> {
    List<FraudRingMemberEntity> findByRingId(String ringId);
    List<FraudRingMemberEntity> findByEntityTypeAndEntityId(String entityType, String entityId);
}

