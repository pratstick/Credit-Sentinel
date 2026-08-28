package com.tvs.sentinel.repository;

import com.tvs.sentinel.domain.LocationEntity;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface LocationRepository extends JpaRepository<LocationEntity, String> {
    List<LocationEntity> findByPincode(String pincode);
    List<LocationEntity> findByCity(String city);
}

