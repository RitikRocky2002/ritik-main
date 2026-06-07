package com.neobank.dto;

import java.time.LocalDateTime;

public class RewardResponse {

    private Long id;
    private Long userId;
    private int pointsBalance;
    private LocalDateTime lastUpdated;

    public RewardResponse() {
    }

    public RewardResponse(Long id, Long userId, int pointsBalance, LocalDateTime lastUpdated) {
        this.id = id;
        this.userId = userId;
        this.pointsBalance = pointsBalance;
        this.lastUpdated = lastUpdated;
    }

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    public Long getUserId() { return userId; }
    public void setUserId(Long userId) { this.userId = userId; }

    public int getPointsBalance() { return pointsBalance; }
    public void setPointsBalance(int pointsBalance) { this.pointsBalance = pointsBalance; }

    public LocalDateTime getLastUpdated() { return lastUpdated; }
    public void setLastUpdated(LocalDateTime lastUpdated) { this.lastUpdated = lastUpdated; }
}
