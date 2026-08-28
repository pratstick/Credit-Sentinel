package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.DeviceEntity;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface DeviceRepository extends JpaRepository<DeviceEntity, String> {
    Optional<DeviceEntity> findByDeviceFingerprintHash(String fingerprintHash);
}

