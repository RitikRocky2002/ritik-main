import { CommonModule, CurrencyPipe } from '@angular/common';
import { AfterViewInit, Component, ElementRef, inject, signal, viewChild } from '@angular/core';
import { Chart, registerables } from 'chart.js';

import { Auth } from '../services/auth';
import { InsightsService } from '../services/insights';
import { FinancialInsights } from '../core/models/insights.model';

Chart.register(...registerables);

@Component({
  selector: 'app-insights',
  standalone: true,
  imports: [CommonModule, CurrencyPipe],
  templateUrl: './insights.html',
  styleUrl: './insights.css',
})
export class InsightsDashboardComponent implements AfterViewInit {
  private readonly insightsService = inject(InsightsService);
  private readonly auth = inject(Auth);

  readonly trendChartRef = viewChild<ElementRef<HTMLCanvasElement>>('trendChart');
  private chartInstance: Chart | null = null;

  readonly isLoading = signal(false);
  readonly errorMessage = signal('');
  readonly insights = signal<FinancialInsights | null>(null);

  constructor() {
    this.loadInsights();
  }

  loadInsights(): void {
    this.isLoading.set(true);
    this.errorMessage.set('');

    const decoded = this.auth.getDecodedToken();
    const userId = decoded?.['userId'];

    if (!userId) {
      this.errorMessage.set('Failed to resolve authenticated user.');
      this.isLoading.set(false);
      return;
    }

    this.insightsService.getInsights(userId).subscribe({
      next: (res: FinancialInsights) => {
        this.insights.set(res);
        this.isLoading.set(false);
        setTimeout(() => this.renderTrendChart(), 100);
      },
      error: (err: any) => {
        this.errorMessage.set(err.error?.message || 'Failed to load financial insights.');
        this.isLoading.set(false);
      },
    });
  }

  ngAfterViewInit(): void {
    setTimeout(() => this.renderTrendChart(), 500);
  }

  private renderTrendChart(): void {
    const canvas = this.trendChartRef()?.nativeElement;
    if (!canvas) return;
    if (this.chartInstance) this.chartInstance.destroy();

    const data = this.insights();
    if (!data || !data.trendSummary || data.trendSummary.length === 0) return;

    const labels = data.trendSummary.map(entry => entry.monthLabel);
    const trendIncome = data.trendSummary.map(entry => entry.totalIncome);
    const trendExpense = data.trendSummary.map(entry => entry.totalExpense);

    this.chartInstance = new Chart(canvas, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [
          {
            label: 'Income',
            data: trendIncome,
            backgroundColor: '#34d399',
            borderRadius: 4,
          },
          {
            label: 'Expense',
            data: trendExpense,
            backgroundColor: '#f87171',
            borderRadius: 4,
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              color: '#8892a8',
              font: { family: 'Outfit, Inter, sans-serif', size: 12, weight: 'bold' }
            }
          }
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: '#8892a8', font: { family: 'Outfit, Inter, sans-serif' } }
          },
          y: {
            grid: { color: 'rgba(255, 255, 255, 0.05)' },
            ticks: { color: '#8892a8', font: { family: 'Outfit, Inter, sans-serif' } }
          }
        }
      }
    });
  }
}
