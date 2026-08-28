package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.MobileIdentifierEntity;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface MobileIdentifierRepository extends JpaRepository<MobileIdentifierEntity, String> {
    Optional<MobileIdentifierEntity> findByPhoneHash(String phoneHash);
}

