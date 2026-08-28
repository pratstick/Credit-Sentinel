package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.DealerEntity;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface DealerRepository extends JpaRepository<DealerEntity, String> {
    Optional<DealerEntity> findByDealerCode(String dealerCode);
}

