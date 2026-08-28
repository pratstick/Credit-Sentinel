package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;

@Entity
@Table(name = "devices")
public class DeviceEntity {

    @Id
    @Column(name = "device_id", length = 64, nullable = false)
    private String deviceId;

    @Column(name = "device_fingerprint_hash", length = 64, unique = true, nullable = false)
    private String deviceFingerprintHash;

    @Column(name = "device_model", length = 100)
    private String deviceModel;

    @Column(name = "os_version", length = 100)
    private String osVersion;

    @Column(name = "ip_address_hash", length = 64)
    private String ipAddressHash;

    @Column(name = "first_seen_at", nullable = false)
    private Instant firstSeenAt = Instant.now();

    @Column(name = "last_seen_at", nullable = false)
    private Instant lastSeenAt = Instant.now();

    public DeviceEntity() {}

    public DeviceEntity(String deviceId, String deviceFingerprintHash, String deviceModel, String osVersion, String ipAddressHash) {
        this.deviceId = deviceId;
        this.deviceFingerprintHash = deviceFingerprintHash;
        this.deviceModel = deviceModel;
        this.osVersion = osVersion;
        this.ipAddressHash = ipAddressHash;
        this.firstSeenAt = Instant.now();
        this.lastSeenAt = Instant.now();
    }

    public String getDeviceId() { return deviceId; }
    public void setDeviceId(String deviceId) { this.deviceId = deviceId; }

    public String getDeviceFingerprintHash() { return deviceFingerprintHash; }
    public void setDeviceFingerprintHash(String deviceFingerprintHash) { this.deviceFingerprintHash = deviceFingerprintHash; }

    public String getDeviceModel() { return deviceModel; }
    public void setDeviceModel(String deviceModel) { this.deviceModel = deviceModel; }

    public String getOsVersion() { return osVersion; }
    public void setOsVersion(String osVersion) { this.osVersion = osVersion; }

    public String getIpAddressHash() { return ipAddressHash; }
    public void setIpAddressHash(String ipAddressHash) { this.ipAddressHash = ipAddressHash; }

    public Instant getFirstSeenAt() { return firstSeenAt; }
    public void setFirstSeenAt(Instant firstSeenAt) { this.firstSeenAt = firstSeenAt; }

    public Instant getLastSeenAt() { return lastSeenAt; }
    public void setLastSeenAt(Instant lastSeenAt) { this.lastSeenAt = lastSeenAt; }
}

