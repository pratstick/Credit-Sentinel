package com.tvs.sentinel.risk;

import java.util.List;
import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "sentinel.rules")
public class RuleEngineProperties {
    private Signal sharedDevice = new Signal(3, 26);
    private Signal sharedMobile = new Signal(3, 18);
    private Signal sharedBankAccount = new Signal(3, 18);
    private Velocity applicationVelocity = new Velocity();
    private Signal serialGuarantor = new Signal(3, 10);
    private Dealer dealer = new Dealer();
    private Decision decision = new Decision();

    public Signal getSharedDevice() { return sharedDevice; }
    public void setSharedDevice(Signal sharedDevice) { this.sharedDevice = sharedDevice; }
    public Signal getSharedMobile() { return sharedMobile; }
    public void setSharedMobile(Signal sharedMobile) { this.sharedMobile = sharedMobile; }
    public Signal getSharedBankAccount() { return sharedBankAccount; }
    public void setSharedBankAccount(Signal sharedBankAccount) { this.sharedBankAccount = sharedBankAccount; }
    public Velocity getApplicationVelocity() { return applicationVelocity; }
    public void setApplicationVelocity(Velocity applicationVelocity) { this.applicationVelocity = applicationVelocity; }
    public Signal getSerialGuarantor() { return serialGuarantor; }
    public void setSerialGuarantor(Signal serialGuarantor) { this.serialGuarantor = serialGuarantor; }
    public Dealer getDealer() { return dealer; }
    public void setDealer(Dealer dealer) { this.dealer = dealer; }
    public Decision getDecision() { return decision; }
    public void setDecision(Decision decision) { this.decision = decision; }

    public static class Signal {
        private int threshold;
        private int score;
        public Signal() {}
        public Signal(int threshold, int score) { this.threshold = threshold; this.score = score; }
        public int getThreshold() { return threshold; }
        public void setThreshold(int threshold) { this.threshold = threshold; }
        public int getScore() { return score; }
        public void setScore(int score) { this.score = score; }
    }

    public static class Dealer extends Signal {
        private List<String> highRiskTiers = List.of("HIGH", "BLOCKED");
        public Dealer() { super(1, 15); }
        public List<String> getHighRiskTiers() { return highRiskTiers; }
        public void setHighRiskTiers(List<String> highRiskTiers) { this.highRiskTiers = highRiskTiers; }
    }

    public static class Velocity extends Signal {
        private int windowHours = 24;
        public Velocity() { super(3, 6); }
        public int getWindowHours() { return windowHours; }
        public void setWindowHours(int windowHours) { this.windowHours = windowHours; }
    }

    public static class Decision {
        private int reviewThreshold = 30;
        private int declineThreshold = 80;
        public int getReviewThreshold() { return reviewThreshold; }
        public void setReviewThreshold(int reviewThreshold) { this.reviewThreshold = reviewThreshold; }
        public int getDeclineThreshold() { return declineThreshold; }
        public void setDeclineThreshold(int declineThreshold) { this.declineThreshold = declineThreshold; }
    }
}
