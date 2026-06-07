package com.neobank.controller;

import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import com.neobank.dto.AdminDashboardDTO;
import com.neobank.dto.PendingApprovalDTO;
import com.neobank.dto.TransactionResponse;
import com.neobank.dto.UserActivityDTO;
import com.neobank.service.AdminService;

@RestController
@RequestMapping("/admin")
public class AdminController {

	@Autowired
	private AdminService adminService;

	// =========================
	// DASHBOARD
	// =========================

	@GetMapping("/dashboard")
	public AdminDashboardDTO getDashboardStats() {
		return adminService.getDashboardStats();
	}

	// =========================
	// SYSTEM HEALTH
	// =========================

	@GetMapping("/system-health")
	public Map<String, Object> getSystemHealth() {
		return adminService.getSystemHealth();
	}

	// =========================
	// PENDING APPROVALS (COMBINED)
	// =========================

	@GetMapping("/pending-approvals")
	public List<PendingApprovalDTO> getPendingApprovals(@RequestParam(required = false) String module) {
		return adminService.getPendingApprovals(module);
	}

	// =========================
	// USERS (SUPPORT PAGINATION & DETAILS)
	// =========================

	@GetMapping("/users")
	public ResponseEntity<?> getAllUsers(
			@RequestParam(required = false) Integer page,
			@RequestParam(required = false) Integer size) {
		if (page != null && size != null) {
			return ResponseEntity.ok(adminService.getAllUsers(PageRequest.of(page, size)));
		}
		return ResponseEntity.ok(adminService.getAllUsers());
	}

	@PatchMapping("/users/{userId}/status")
	public ResponseEntity<Map<String, String>> updateUserStatus(
			@PathVariable Long userId,
			@RequestBody Map<String, Boolean> payload,
			java.security.Principal principal) {
		if (principal == null) {
			throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Unauthorized access");
		}

		Boolean isActive = payload.get("isActive");
		if (isActive == null) {
			isActive = payload.get("active"); // fallback
		}
		if (isActive == null) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "isActive parameter is required");
		}

		adminService.updateUserStatus(userId, isActive, principal.getName());
		return ResponseEntity.ok(Map.of("message", "User status updated successfully"));
	}

	@GetMapping("/users/{userId}/activity")
	public ResponseEntity<UserActivityDTO> getUserActivity(@PathVariable Long userId) {
		return ResponseEntity.ok(adminService.getUserActivity(userId));
	}

	// =========================
	// ACCOUNTS
	// =========================

	@GetMapping("/accounts")
	public List<Map<String, Object>> getAllAccounts() {
		return adminService.getAllAccounts();
	}

	// =========================
	// ACCOUNT APPROVAL (LEGACY COMPATIBILITY)
	// =========================

	@GetMapping("/accounts/pending")
	public List<Map<String, Object>> getPendingAccounts() {
		return adminService.getPendingAccounts();
	}

	@PutMapping("/accounts/{id}/approve")
	public void approveAccount(@PathVariable Long id) {
		adminService.approveAccount(id);
	}

	@PutMapping("/accounts/{id}/reject")
	public void rejectAccount(@PathVariable Long id) {
		adminService.rejectAccount(id);
	}

	// =========================
	// TRANSACTIONS
	// =========================

	@GetMapping("/transactions/recent")
	public List<TransactionResponse> getRecentTransactions(@RequestParam(defaultValue = "10") int size) {
		return adminService.getRecentTransactions(size);
	}
}
