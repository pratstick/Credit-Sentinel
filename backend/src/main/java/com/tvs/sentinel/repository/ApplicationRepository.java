package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.ApplicationEntity;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface ApplicationRepository extends JpaRepository<ApplicationEntity, String> {
    List<ApplicationEntity> findByCustomer_CustomerId(String customerId);
    List<ApplicationEntity> findByDealer_DealerId(String dealerId);
    List<ApplicationEntity> findByDevice_DeviceId(String deviceId);
    List<ApplicationEntity> findByMobile_MobileId(String mobileId);
    List<ApplicationEntity> findByBankAccount_AccountId(String accountId);
    List<ApplicationEntity> findByApplicationStatus(String status);
}

