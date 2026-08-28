package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.PaymentEntity;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface PaymentRepository extends JpaRepository<PaymentEntity, String> {
    List<PaymentEntity> findByLoan_LoanId(String loanId);
    List<PaymentEntity> findByPaymentStatus(String status);
}

