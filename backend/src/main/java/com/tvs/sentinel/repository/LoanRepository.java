package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.LoanEntity;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface LoanRepository extends JpaRepository<LoanEntity, String> {
    Optional<LoanEntity> findByApplication_ApplicationId(String applicationId);
    List<LoanEntity> findByCustomer_CustomerId(String customerId);
    List<LoanEntity> findByStatus(String status);
}

