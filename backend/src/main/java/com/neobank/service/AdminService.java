package com.neobank.service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import com.neobank.dto.AdminDashboardDTO;
import com.neobank.dto.PendingApprovalDTO;
import com.neobank.dto.TransactionResponse;
import com.neobank.dto.UserActivityDTO;
import com.neobank.entity.Account;
import com.neobank.entity.LoanApplication;
import com.neobank.entity.Transaction;
import com.neobank.entity.User;
import com.neobank.enums.AccountStatus;
import com.neobank.enums.LoanStatus;
import com.neobank.enums.Role;
import com.neobank.repository.AccountRepository;
import com.neobank.repository.AdminDashboardRepository;
import com.neobank.repository.LoanApplicationRepository;
import com.neobank.repository.TransactionRepository;
import com.neobank.repository.UserRepository;
import com.neobank.security.SessionListener;

@Service
public class AdminService {

	private static final Logger logger = LoggerFactory.getLogger(AdminService.class);

	@Autowired
	private UserRepository userRepository;

	@Autowired
	private AccountRepository accountRepository;

	@Autowired
	private TransactionRepository transactionRepository;

	@Autowired
	private AdminDashboardRepository adminDashboardRepository;

	@Autowired
	private LoanApplicationRepository loanApplicationRepository;

	@Autowired
	private AuthService authService;

	@Autowired
	private JdbcTemplate jdbcTemplate;

	// =========================
	// DASHBOARD
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public AdminDashboardDTO getDashboardStats() {
		long totalUsers = adminDashboardRepository.countAllUsers();
		long totalActiveUsers = adminDashboardRepository.countAllActiveUsers();
		long totalLoans = adminDashboardRepository.countAllLoans();

		long pendingLoans = adminDashboardRepository.countPendingLoans();
		long pendingAccounts = adminDashboardRepository.countPendingAccounts();
		long pendingApprovals = pendingLoans + pendingAccounts;

		long totalTransactions = adminDashboardRepository.countAllTransactions();

		BigDecimal totalIncome = adminDashboardRepository.getTotalIncomePlatform();
		BigDecimal totalExpense = adminDashboardRepository.getTotalExpensePlatform();
		BigDecimal platformSavingsRate = BigDecimal.ZERO;

		if (totalIncome != null && totalIncome.compareTo(BigDecimal.ZERO) > 0) {
			BigDecimal incomeDiff = totalIncome.subtract(totalExpense != null ? totalExpense : BigDecimal.ZERO);
			platformSavingsRate = incomeDiff.multiply(new BigDecimal(100))
					.divide(totalIncome, 2, RoundingMode.HALF_UP);
		}

		return new AdminDashboardDTO(totalUsers, totalActiveUsers, totalLoans, pendingApprovals, totalTransactions, platformSavingsRate);
	}

	// =========================
	// SYSTEM HEALTH MONITORING
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public Map<String, Object> getSystemHealth() {
		String dbStatus = "UP";
		try {
			jdbcTemplate.queryForObject("SELECT 1", Integer.class);
		} catch (Exception e) {
			dbStatus = "DOWN";
		}

		long serverUptimeSeconds = java.lang.management.ManagementFactory.getRuntimeMXBean().getUptime() / 1000;
		int activeSessions = SessionListener.getActiveSessions();

		Map<String, Object> health = new HashMap<>();
		health.put("dbStatus", dbStatus);
		health.put("activeSessions", activeSessions);
		health.put("serverUptimeSeconds", serverUptimeSeconds);

		return health;
	}

	// =========================
	// PENDING APPROVALS
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public List<PendingApprovalDTO> getPendingApprovals(String module) {
		List<PendingApprovalDTO> approvals = new ArrayList<>();

		boolean fetchLoans = (module == null || "LOAN".equalsIgnoreCase(module));
		boolean fetchAccounts = (module == null || "ACCOUNT".equalsIgnoreCase(module));

		if (fetchLoans) {
			List<LoanApplication> pendingLoans = loanApplicationRepository.findAllByStatus(LoanStatus.PENDING);
			for (LoanApplication loan : pendingLoans) {
				approvals.add(new PendingApprovalDTO(
						loan.getId(),
						"LOAN_APPLICATION",
						loan.getUser() != null ? loan.getUser().getFullName() : "Unknown",
						loan.getLoanProduct() != null ? loan.getLoanProduct().getProductName() : "Unknown Loan Product",
						loan.getRequestedAmount(),
						loan.getAppliedAt()
				));
			}
		}

		if (fetchAccounts) {
			List<Account> pendingAccounts = accountRepository.findByAccountStatus(AccountStatus.PENDING_APPROVAL);
			for (Account acc : pendingAccounts) {
				approvals.add(new PendingApprovalDTO(
						acc.getId(),
						"ACCOUNT_APPROVAL",
						acc.getUser() != null ? acc.getUser().getFullName() : "Unknown",
						acc.getAccountType() != null ? acc.getAccountType().name() : "SAVINGS",
						acc.getBalance() != null ? acc.getBalance() : BigDecimal.ZERO,
						acc.getCreatedAt()
				));
			}
		}

		// Order oldest-first
		approvals.sort((a1, a2) -> {
			if (a1.getAppliedAt() == null && a2.getAppliedAt() == null) return 0;
			if (a1.getAppliedAt() == null) return 1;
			if (a2.getAppliedAt() == null) return -1;
			return a1.getAppliedAt().compareTo(a2.getAppliedAt());
		});

		return approvals;
	}

	// =========================
	// USERS
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public List<Map<String, Object>> getAllUsers() {
		return userRepository.findAll().stream().map(this::toUserResponse).toList();
	}

	@PreAuthorize("hasRole('ADMIN')")
	public Page<Map<String, Object>> getAllUsers(Pageable pageable) {
		return userRepository.findAll(pageable).map(this::toUserResponse);
	}

	@Transactional
	@PreAuthorize("hasRole('ADMIN')")
	public void updateUserStatus(Long userId, boolean isActive, String actingAdminEmail) {
		User admin = userRepository.findByEmail(actingAdminEmail)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Acting admin user not found"));

		if (admin.getId().equals(userId) && !isActive) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "An admin cannot deactivate their own account");
		}

		User user = userRepository.findById(userId)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));

		user.setIsActive(isActive);
		userRepository.save(user);

		// Audit logging
		logger.info("[AUDIT LOG] actingAdminId: {}, action: {}, targetResourceType: {}, targetResourceId: {}, targetUserId: {}, timestamp: {}",
				admin.getId(), "UPDATE_USER_STATUS_" + (isActive ? "ACTIVATE" : "DEACTIVATE"), "USER", userId, userId, LocalDateTime.now());
	}

	// =========================
	// USER ACTIVITY
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public UserActivityDTO getUserActivity(Long userId) {
		Pageable pageable = PageRequest.of(0, 20);
		List<TransactionResponse> recentTxs = transactionRepository.findRecentTransactionsByUserId(userId, pageable)
				.stream().map(this::toTransactionResponse).toList();

		List<LocalDateTime> loginEvents = authService.getLoginEvents(userId);

		return new UserActivityDTO(recentTxs, loginEvents);
	}

	// =========================
	// ACCOUNTS (ALL)
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public List<Map<String, Object>> getAllAccounts() {
		return accountRepository.findAll().stream().map(this::toAccountResponse).toList();
	}

	// =========================
	// ACCOUNT APPROVAL
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public List<Map<String, Object>> getPendingAccounts() {
		return accountRepository.findByAccountStatus(AccountStatus.PENDING_APPROVAL).stream()
				.map(this::toAccountResponse).toList();
	}

	@Transactional
	@PreAuthorize("hasRole('ADMIN')")
	public void approveAccount(Long accountId) {
		Account account = accountRepository.findById(accountId)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Account not found"));

		if (account.getAccountStatus() != AccountStatus.PENDING_APPROVAL) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Account is not pending approval");
		}

		account.setAccountStatus(AccountStatus.APPROVED);
		account.setIsActive(true);
		accountRepository.save(account);

		// Audit logging
		String adminEmail = SecurityContextHolder.getContext().getAuthentication().getName();
		User admin = userRepository.findByEmail(adminEmail)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Acting admin not found"));

		logger.info("[AUDIT LOG] actingAdminId: {}, action: {}, targetResourceType: {}, targetResourceId: {}, targetUserId: {}, timestamp: {}",
				admin.getId(), "APPROVE_ACCOUNT", "ACCOUNT", accountId, account.getUser() != null ? account.getUser().getId() : null, LocalDateTime.now());
	}

	@Transactional
	@PreAuthorize("hasRole('ADMIN')")
	public void rejectAccount(Long accountId) {
		Account account = accountRepository.findById(accountId)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Account not found"));

		if (account.getAccountStatus() != AccountStatus.PENDING_APPROVAL) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Account is not pending approval");
		}

		account.setAccountStatus(AccountStatus.REJECTED);
		account.setIsActive(false);
		accountRepository.save(account);

		// Audit logging
		String adminEmail = SecurityContextHolder.getContext().getAuthentication().getName();
		User admin = userRepository.findByEmail(adminEmail)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Acting admin not found"));

		logger.info("[AUDIT LOG] actingAdminId: {}, action: {}, targetResourceType: {}, targetResourceId: {}, targetUserId: {}, timestamp: {}",
				admin.getId(), "REJECT_ACCOUNT", "ACCOUNT", accountId, account.getUser() != null ? account.getUser().getId() : null, LocalDateTime.now());
	}

	// =========================
	// TRANSACTIONS
	// =========================

	@PreAuthorize("hasRole('ADMIN')")
	public List<TransactionResponse> getRecentTransactions(int size) {
		return transactionRepository.findAll(PageRequest.of(0, size, Sort.by(Sort.Direction.DESC, "transactionDate")))
				.getContent().stream().map(this::toTransactionResponse).toList();
	}

	// =========================
	// MAPPERS
	// =========================

	private Map<String, Object> toUserResponse(User user) {
		Map<String, Object> map = new LinkedHashMap<>();
		map.put("id", user.getId());
		map.put("email", user.getEmail());
		map.put("fullName", user.getFullName());
		map.put("role", user.getRole());
		map.put("isActive", user.getIsActive());
		map.put("createdAt", user.getCreatedAt() != null ? user.getCreatedAt().toString() : null);
		return map;
	}

	private Map<String, Object> toAccountResponse(Account account) {
		Map<String, Object> map = new LinkedHashMap<>();
		map.put("id", account.getId());
		map.put("accountNumber", account.getAccountNumber());
		map.put("accountType", account.getAccountType());
		map.put("balance", account.getBalance());
		map.put("accountStatus", account.getAccountStatus());
		map.put("isActive", account.getIsActive());
		map.put("createdAt", account.getCreatedAt() != null ? account.getCreatedAt().toString() : null);

		if (account.getUser() != null) {
			map.put("userId", account.getUser().getId());
			map.put("userEmail", account.getUser().getEmail());
		}

		return map;
	}

	private TransactionResponse toTransactionResponse(Transaction transaction) {
		return new TransactionResponse(transaction.getId(), transaction.getAccount().getId(),
				transaction.getAccount().getAccountNumber(), transaction.getTransactionType(), transaction.getAmount(),
				transaction.getBalanceAfter(), transaction.getDescription(), transaction.getTransactionDate());
	}
}