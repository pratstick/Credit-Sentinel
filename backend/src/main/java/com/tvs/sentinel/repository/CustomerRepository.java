package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.CustomerEntity;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface CustomerRepository extends JpaRepository<CustomerEntity, String> {
    Optional<CustomerEntity> findByPhoneHash(String phoneHash);
    Optional<CustomerEntity> findByNationalIdHash(String nationalIdHash);
}

