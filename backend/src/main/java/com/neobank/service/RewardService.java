package com.neobank.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import com.neobank.dto.RewardResponse;
import com.neobank.entity.Reward;
import com.neobank.entity.User;
import com.neobank.repository.RewardRepository;
import com.neobank.repository.UserRepository;

@Service
public class RewardService {

    @Autowired
    private RewardRepository rewardRepository;

    @Autowired
    private UserRepository userRepository;

    @Transactional
    public RewardResponse getRewardBalance(Long userId) {
        User authenticatedUser = getAuthenticatedUser();

        if (!authenticatedUser.getId().equals(userId)) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "You cannot access another user's rewards.");
        }

        Reward reward = rewardRepository.findByUserId(userId).orElseGet(() -> {
            Reward r = new Reward();
            r.setUser(authenticatedUser);
            r.setPointsBalance(0);
            return rewardRepository.save(r);
        });

        return new RewardResponse(reward.getId(), userId, reward.getPointsBalance(), reward.getLastUpdated());
    }

    @Transactional
    public void addPoints(Long userId, int points) {
        Reward reward = rewardRepository.findByUserId(userId).orElseGet(() -> {
            User user = userRepository.findById(userId)
                    .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));
            Reward r = new Reward();
            r.setUser(user);
            r.setPointsBalance(0);
            return r;
        });
        reward.setPointsBalance(reward.getPointsBalance() + points);
        rewardRepository.save(reward);
    }

    @Transactional
    public void deductPoints(Long userId, int points) {
        Reward reward = rewardRepository.findByUserId(userId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "No reward record found."));
        if (reward.getPointsBalance() < points) {
            throw new ResponseStatusException(HttpStatus.UNPROCESSABLE_ENTITY, "Insufficient reward points. Balance cannot go below zero.");
        }
        reward.setPointsBalance(reward.getPointsBalance() - points);
        rewardRepository.save(reward);
    }

    @Transactional
    public RewardResponse getRewardBalanceByEmail(String email) {
        User user = userRepository.findByEmail(email)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));
        Reward reward = rewardRepository.findByUserId(user.getId()).orElseGet(() -> {
            Reward r = new Reward();
            r.setUser(user);
            r.setPointsBalance(0);
            return rewardRepository.save(r);
        });
        return new RewardResponse(reward.getId(), user.getId(), reward.getPointsBalance(), reward.getLastUpdated());
    }

    @Transactional
    public void deductPointsByEmail(String email, int points) {
        User user = userRepository.findByEmail(email)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));
        deductPoints(user.getId(), points);
    }

    private User getAuthenticatedUser() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !authentication.isAuthenticated()) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Authentication is required");
        }
        Object principal = authentication.getPrincipal();
        String email;
        if (principal instanceof UserDetails userDetails) {
            email = userDetails.getUsername();
        } else if (principal instanceof String str && !"anonymousUser".equals(str)) {
            email = str;
        } else {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Authentication is required");
        }
        return userRepository.findByEmail(email)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Authenticated user not found"));
    }
}
