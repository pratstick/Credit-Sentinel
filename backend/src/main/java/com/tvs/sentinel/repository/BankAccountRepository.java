package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.BankAccountEntity;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface BankAccountRepository extends JpaRepository<BankAccountEntity, String> {
    Optional<BankAccountEntity> findByAccountNumberHash(String accountNumberHash);
}

