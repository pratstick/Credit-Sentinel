package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.ApplicationEntity;
import java.util.List;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

@Repository
public interface ApplicationRepository extends JpaRepository<ApplicationEntity, String> {
    List<ApplicationEntity> findByCustomer_CustomerId(String customerId);
    List<ApplicationEntity> findByDealer_DealerId(String dealerId);
    List<ApplicationEntity> findByDevice_DeviceId(String deviceId);
    List<ApplicationEntity> findByMobile_MobileId(String mobileId);
    List<ApplicationEntity> findByBankAccount_AccountId(String accountId);
    List<ApplicationEntity> findByApplicationStatus(String status);

    @Query("SELECT a FROM ApplicationEntity a LEFT JOIN RiskDecisionEntity rd ON rd.application = a GROUP BY a.applicationId, a.customer, a.dealer, a.device, a.mobile, a.bankAccount, a.location, a.guarantorCustomer, a.loanType, a.requestedAmount, a.tenureMonths, a.applicationStatus, a.createdAt, a.updatedAt ORDER BY COALESCE(MAX(rd.riskScore), -1) DESC, a.createdAt DESC")
    Page<ApplicationEntity> findAllOrderByRiskScoreDesc(Pageable pageable);
}
