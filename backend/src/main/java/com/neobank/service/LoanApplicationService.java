package com.neobank.service;

import java.time.LocalDateTime;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import com.neobank.dto.LoanApplicationRequestDTO;
import com.neobank.dto.LoanApplicationResponseDTO;
import com.neobank.dto.LoanDecisionDTO;
import com.neobank.entity.LoanApplication;
import com.neobank.entity.LoanProduct;
import com.neobank.entity.User;
import com.neobank.enums.LoanStatus;
import com.neobank.repository.LoanApplicationRepository;
import com.neobank.repository.LoanProductRepository;
import com.neobank.repository.UserRepository;

@Service
public class LoanApplicationService {

    @Autowired
    private LoanApplicationRepository loanApplicationRepository;

    @Autowired
    private LoanProductRepository loanProductRepository;

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private LoanAccountService loanAccountService;

    @Autowired
    private LoanRepaymentService loanRepaymentService;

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
        return userRepository.findByEmail(email).orElseThrow(
                () -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Authenticated user not found"));
    }

    @Transactional
    public LoanApplicationResponseDTO apply(LoanApplicationRequestDTO request) {
        User user = getAuthenticatedUser();

        LoanProduct product = loanProductRepository.findById(request.getLoanProductId())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid Loan Product ID"));

        // Validate Amount
        if (request.getRequestedAmount() == null ||
            request.getRequestedAmount().compareTo(product.getMinAmount()) < 0 ||
            request.getRequestedAmount().compareTo(product.getMaxAmount()) > 0) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "Requested amount must fall strictly within the minimum and maximum limits of the selected loan product");
        }

        // Validate Tenure
        String[] allowed = product.getAllowedTenures().split(",");
        String reqTenureStr = String.valueOf(request.getRequestedTenureMonths());
        boolean tenureValid = Arrays.stream(allowed)
                .map(String::trim)
                .anyMatch(t -> t.equals(reqTenureStr));

        if (!tenureValid) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "Requested tenure must exactly match one of the allowed tenures configured for the selected product");
        }

        // Check for Duplicate PENDING application
        boolean duplicateExists = loanApplicationRepository.existsByUserIdAndLoanProductIdAndStatus(
                user.getId(), product.getId(), LoanStatus.PENDING);
        if (duplicateExists) {
            throw new ResponseStatusException(HttpStatus.CONFLICT,
                    "A duplicate application for the same product while a PENDING application already exists is not allowed");
        }

        LoanApplication app = new LoanApplication();
        app.setUser(user);
        app.setLoanProduct(product);
        app.setRequestedAmount(request.getRequestedAmount());
        app.setRequestedTenureMonths(request.getRequestedTenureMonths());
        app.setStatus(LoanStatus.PENDING);

        LoanApplication saved = loanApplicationRepository.save(app);
        return toDTO(saved);
    }

    @Transactional(readOnly = true)
    public List<LoanApplicationResponseDTO> getMyApplications() {
        User user = getAuthenticatedUser();
        return loanApplicationRepository.findAllByUserId(user.getId()).stream()
                .map(this::toDTO)
                .collect(Collectors.toList());
    }

    @Transactional(readOnly = true)
    public List<LoanApplicationResponseDTO> getAdminApplications(LoanStatus status) {
        List<LoanApplication> list;
        if (status != null) {
            list = loanApplicationRepository.findAllByStatus(status);
        } else {
            list = loanApplicationRepository.findAll();
        }
        return list.stream()
                .map(this::toDTO)
                .collect(Collectors.toList());
    }

    @Transactional
    public LoanApplicationResponseDTO decide(Long id, LoanDecisionDTO request) {
        LoanApplication app = loanApplicationRepository.findById(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Loan application not found"));

        if (app.getStatus() != LoanStatus.PENDING) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Application has already been decided");
        }

        app.setStatus(request.getDecision());
        app.setDecidedAt(LocalDateTime.now());
        app.setAdminRemarks(request.getAdminRemarks());

        LoanApplication saved = loanApplicationRepository.save(app);

        if (request.getDecision() == LoanStatus.APPROVED) {
            // Atomic creation of Loan Account and Repayment Schedule
            var account = loanAccountService.createAccountInternal(saved);
            loanRepaymentService.generateScheduleInternal(account);
        }

        return toDTO(saved);
    }

    public LoanApplicationResponseDTO toDTO(LoanApplication app) {
        return new LoanApplicationResponseDTO(
                app.getId(),
                app.getUser().getId(),
                app.getUser().getEmail(),
                app.getUser().getFullName(),
                app.getLoanProduct().getId(),
                app.getLoanProduct().getProductName(),
                app.getRequestedAmount(),
                app.getRequestedTenureMonths(),
                app.getStatus(),
                app.getAdminRemarks(),
                app.getAppliedAt(),
                app.getDecidedAt()
        );
    }
}
