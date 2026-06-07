import { CommonModule, CurrencyPipe, DatePipe } from '@angular/common';
import { AfterViewInit, Component, ElementRef, inject, signal, viewChild, OnDestroy, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { Chart, registerables } from 'chart.js';

import { AdminService } from '../../services/admin';
import { Auth } from '../../services/auth';
import {
  AdminAccount,
  AdminUser,
  PendingApproval,
  SystemHealth,
  UserActivity
} from '../../core/models/admin.model';

Chart.register(...registerables);

@Component({
  selector: 'app-admin-dashboard',
  standalone: true,
  imports: [CommonModule, DatePipe, CurrencyPipe],
  templateUrl: './admin-dashboard.html',
  styleUrl: './admin-dashboard.css',
})
export class AdminDashboardComponent implements OnInit, AfterViewInit, OnDestroy {
  private readonly adminService = inject(AdminService);
  private readonly router = inject(Router);
  private readonly auth = inject(Auth);

  readonly accountChartRef = viewChild<ElementRef<HTMLCanvasElement>>('accountChart');
  private chartInstance: Chart | null = null;
  private autoRefreshInterval: any = null;

  readonly isLoading = signal(false);
  readonly errorMessage = signal('');
  readonly successMessage = signal('');
  readonly activeTab = signal<'approvals' | 'accounts' | 'users' | 'transactions' | 'health'>('approvals');

  // Stats & Health
  readonly stats = signal<any | null>(null);
  readonly health = signal<SystemHealth | null>(null);

  // Paginated Users List
  readonly users = signal<AdminUser[]>([]);
  readonly usersPage = signal(0);
  readonly usersPageSize = signal(5);
  readonly totalUsersCount = signal(0);
  readonly totalUsersPages = signal(0);

  // Combined Approvals
  readonly combinedApprovals = signal<PendingApproval[]>([]);
  readonly approvalModuleFilter = signal<string>('');

  // Legacy Accounts list
  readonly accounts = signal<AdminAccount[]>([]);
  readonly recentTransactions = signal<any[]>([]);

  // User status toggle confirmation modal state
  readonly showConfirmModal = signal(false);
  readonly userToToggle = signal<AdminUser | null>(null);

  // User activity modal state
  readonly showActivityModal = signal(false);
  readonly selectedUser = signal<AdminUser | null>(null);
  readonly selectedUserActivity = signal<UserActivity | null>(null);
  readonly isLoadingActivity = signal(false);

  ngOnInit(): void {
    this.loadAll();
    // 60 seconds auto-refresh polling
    this.autoRefreshInterval = setInterval(() => {
      this.loadAll();
    }, 60000);
  }

  ngOnDestroy(): void {
    if (this.autoRefreshInterval) {
      clearInterval(this.autoRefreshInterval);
    }
  }

  loadAll(): void {
    this.isLoading.set(true);
    this.errorMessage.set('');

    // 1. Dashboard statistics
    this.adminService.getDashboardStats().subscribe({
      next: (res) => this.stats.set(res),
      error: () => this.errorMessage.set('Failed to load dashboard metrics.'),
    });

    // 2. Paginated Users
    this.loadUsers();

    // 3. Pending Approvals
    this.loadPendingApprovals();

    // 4. Accounts list (Legacy tab support)
    this.adminService.getAccounts().subscribe({
      next: (res) => {
        this.accounts.set(res);
        this.isLoading.set(false);
        setTimeout(() => this.renderAccountChart(), 100);
      },
      error: () => {
        this.errorMessage.set('Failed to load accounts.');
        this.isLoading.set(false);
      },
    });

    // 5. Recent transactions
    this.adminService.getRecentTransactions(10).subscribe({
      next: (res) => this.recentTransactions.set(res),
      error: () => this.errorMessage.set('Failed to load transactions.'),
    });

    // 6. System health monitoring
    this.adminService.getSystemHealth().subscribe({
      next: (res) => this.health.set(res),
      error: () => console.error('Failed to load system health.'),
    });
  }

  setActiveTab(tab: 'approvals' | 'accounts' | 'users' | 'transactions' | 'health'): void {
    this.activeTab.set(tab);
    if (tab === 'accounts') {
      setTimeout(() => this.renderAccountChart(), 100);
    }
  }

  // Load paginated users
  loadUsers(): void {
    this.adminService.getUsersPaginated(this.usersPage(), this.usersPageSize()).subscribe({
      next: (res) => {
        if (res && res.content) {
          this.users.set(res.content);
          this.totalUsersCount.set(res.totalElements);
          this.totalUsersPages.set(res.totalPages);
        } else {
          // fallback to list if not paginated on backend
          this.users.set(Array.isArray(res) ? res : []);
          this.totalUsersPages.set(1);
        }
      },
      error: () => this.errorMessage.set('Failed to load users list.'),
    });
  }

  nextUsersPage(): void {
    if (this.usersPage() < this.totalUsersPages() - 1) {
      this.usersPage.update(p => p + 1);
      this.loadUsers();
    }
  }

  prevUsersPage(): void {
    if (this.usersPage() > 0) {
      this.usersPage.update(p => p - 1);
      this.loadUsers();
    }
  }

  // Load approvals with filter
  loadPendingApprovals(): void {
    const filter = this.approvalModuleFilter();
    this.adminService.getPendingApprovals(filter || undefined).subscribe({
      next: (res) => this.combinedApprovals.set(res),
      error: () => this.errorMessage.set('Failed to load pending approvals.'),
    });
  }

  setApprovalFilter(module: string): void {
    this.approvalModuleFilter.set(module);
    this.loadPendingApprovals();
  }

  // =======================
  // Action approval / reject handlers
  // =======================

  approveAccount(accountId: number): void {
    this.adminService.approveAccount(accountId).subscribe({
      next: () => {
        this.successMessage.set('Account approved successfully.');
        this.loadAll();
        setTimeout(() => this.successMessage.set(''), 4000);
      },
      error: () => this.errorMessage.set('Failed to approve account.'),
    });
  }

  rejectAccount(accountId: number): void {
    this.adminService.rejectAccount(accountId).subscribe({
      next: () => {
        this.successMessage.set('Account rejected.');
        this.loadAll();
        setTimeout(() => this.successMessage.set(''), 4000);
      },
      error: () => this.errorMessage.set('Failed to reject account.'),
    });
  }

  reviewApproval(approval: PendingApproval): void {
    if (approval.type === 'LOAN_APPLICATION') {
      // Navigate to loan decision page
      this.router.navigate(['/admin/loan-decisions']);
    } else {
      // For bank account approvals, directly approve in dashboard
      this.approveAccount(approval.id);
    }
  }

  rejectApproval(approval: PendingApproval): void {
    if (approval.type === 'LOAN_APPLICATION') {
      this.router.navigate(['/admin/loan-decisions']);
    } else {
      this.rejectAccount(approval.id);
    }
  }

  // =======================
  // User Management Toggles
  // =======================

  openToggleStatusConfirm(user: AdminUser): void {
    this.userToToggle.set(user);
    this.showConfirmModal.set(true);
  }

  closeConfirmModal(): void {
    this.showConfirmModal.set(false);
    this.userToToggle.set(null);
  }

  confirmToggleStatus(): void {
    const user = this.userToToggle();
    if (!user) return;

    this.adminService.updateUserStatus(user.id, !user.isActive).subscribe({
      next: () => {
        this.successMessage.set(`User status updated for ${user.fullName}.`);
        this.closeConfirmModal();
        this.loadAll();
        setTimeout(() => this.successMessage.set(''), 4000);
      },
      error: (err: any) => {
        this.errorMessage.set(err.error?.message || 'Failed to update user status.');
        this.closeConfirmModal();
        setTimeout(() => this.errorMessage.set(''), 4000);
      }
    });
  }

  // =======================
  // User Activity Summary
  // =======================

  openUserActivity(user: AdminUser): void {
    this.selectedUser.set(user);
    this.selectedUserActivity.set(null);
    this.showActivityModal.set(true);
    this.isLoadingActivity.set(true);

    this.adminService.getUserActivity(user.id).subscribe({
      next: (res) => {
        this.selectedUserActivity.set(res);
        this.isLoadingActivity.set(false);
      },
      error: () => {
        this.errorMessage.set('Failed to fetch user activities.');
        this.isLoadingActivity.set(false);
      }
    });
  }

  closeActivityModal(): void {
    this.showActivityModal.set(false);
    this.selectedUser.set(null);
    this.selectedUserActivity.set(null);
  }

  // =======================
  // Render visual chart
  // =======================

  ngAfterViewInit(): void {
    setTimeout(() => this.renderAccountChart(), 500);
  }

  private renderAccountChart(): void {
    const canvas = this.accountChartRef()?.nativeElement;
    if (!canvas) return;
    if (this.chartInstance) this.chartInstance.destroy();

    const accs = this.accounts();
    const approved = accs.filter((a) => a.accountStatus === 'APPROVED').length;
    const pending = accs.filter((a) => a.accountStatus === 'PENDING_APPROVAL').length;
    const rejected = accs.filter((a) => a.accountStatus === 'REJECTED').length;

    this.chartInstance = new Chart(canvas, {
      type: 'doughnut',
      data: {
        labels: ['Approved', 'Pending', 'Rejected'],
        datasets: [
          {
            data: [approved, pending, rejected],
            backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
          },
        ],
      },
      options: {
        responsive: true,
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              color: '#8892a8',
              font: { family: 'Outfit, Inter, sans-serif', size: 12, weight: 'bold' }
            }
          }
        },
      },
    });
  }

  formatUptime(seconds: number | undefined): string {
    if (seconds === undefined) return '0s';
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    return `${hrs}h ${mins}m ${secs}s`;
  }

  getCurrentUserEmail(): string | null {
    return this.auth.getUserEmail();
  }
}
