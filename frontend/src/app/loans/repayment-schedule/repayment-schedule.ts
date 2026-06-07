import { Component, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { LoanService } from '../../services/loan';
import { LoanRepayment } from '../../core/models/loan.model';

@Component({
  selector: 'app-repayment-schedule',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './repayment-schedule.html',
  styleUrl: './repayment-schedule.css',
})
export class RepaymentScheduleComponent implements OnInit {
  private readonly loanService = inject(LoanService);
  private readonly route = inject(ActivatedRoute);

  // Route Params
  readonly loanAccountId = signal<number | null>(null);

  // Schedule Data
  readonly repayments = signal<LoanRepayment[]>([]);
  readonly totalElements = signal<number>(0);
  readonly totalPages = signal<number>(0);
  readonly currentPage = signal<number>(0);
  readonly pageSize = signal<number>(10);

  // Filters & State
  readonly activeStatusFilter = signal<string>(''); // empty string means ALL
  readonly isLoading = signal<boolean>(false);
  readonly isPaying = signal<number | null>(null); // holds repayment ID being paid
  readonly successMessage = signal<string>('');
  readonly errorMessage = signal<string>('');

  ngOnInit(): void {
    this.route.paramMap.subscribe(params => {
      const idStr = params.get('id');
      if (idStr) {
        this.loanAccountId.set(+idStr);
        this.loadRepayments();
      }
    });
  }

  loadRepayments(page: number = 0): void {
    const accId = this.loanAccountId();
    if (!accId) return;

    this.isLoading.set(true);
    this.errorMessage.set('');
    
    const filter = this.activeStatusFilter();

    this.loanService.getRepaymentsForAccount(accId, filter || undefined, page, this.pageSize()).subscribe({
      next: (res) => {
        this.repayments.set(res.content || []);
        this.totalElements.set(res.totalElements || 0);
        this.totalPages.set(res.totalPages || 0);
        this.currentPage.set(res.number || 0);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.message || 'Failed to fetch repayment schedule.');
        this.isLoading.set(false);
      }
    });
  }

  setFilter(status: string): void {
    this.activeStatusFilter.set(status);
    this.loadRepayments(0);
  }

  payInstallment(repaymentId: number): void {
    const accId = this.loanAccountId();
    if (!accId) return;

    this.errorMessage.set('');
    this.successMessage.set('');
    this.isPaying.set(repaymentId);

    this.loanService.payInstallment(accId, repaymentId).subscribe({
      next: (res) => {
        this.successMessage.set(`🎉 Installment #${res.instalmentNumber} of ${res.emiAmount} paid successfully!`);
        this.isPaying.set(null);
        this.loadRepayments(this.currentPage());
        setTimeout(() => this.successMessage.set(''), 4000);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.message || 'Repayment processing failed.');
        this.isPaying.set(null);
      }
    });
  }

  changePage(pageOffset: number): void {
    const targetPage = this.currentPage() + pageOffset;
    if (targetPage >= 0 && targetPage < this.totalPages()) {
      this.loadRepayments(targetPage);
    }
  }

  formatAccountNumber(accountId: number | null): string {
    if (!accountId) return '';
    return 'LN-' + accountId.toString().padStart(6, '0');
  }
}
