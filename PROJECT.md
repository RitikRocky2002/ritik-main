# Project: NeoBank360 Angular Frontend Redesign

## Architecture
NeoBank360 is a single-page application built on Angular 21 (standalone components). It uses Tailwind CSS v4 for utility-based styling and a dark glassmorphic design theme configured via CSS custom variables in `styles.css`.
The codebase consists of:
- Public Auth/Landing routes (Home, Login, Register, Contact)
- Customer space routes (Dashboard, Transaction History, Budget, Bills, Rewards, Insights, User Profile)
- Customer Loans space routes (Apply, My Loans, Repayment Schedule)
- Admin workspace routes (Admin Dashboard, Loan Products Management, Loan Decisions)
- Shared Layout (Navbar component, App root component layout wrappers)

## Milestones

| # | Name | Scope | Dependencies | Status | Conversation ID |
|---|------|-------|--------------|--------|-----------------|
| E2E | E2E Testing Track | Define test architecture, feature inventory, write opaque-box test suite (Tiers 1-4), publish `TEST_READY.md`. | None | IN_PROGRESS | 973b02dd-6924-4502-9f6f-283786e874ea |
| 1 | Styles & Navbar | Set up CSS custom variables, global design tokens in `styles.css` and `app.css`, and redesign `Navbar` component (responsive mobile menu). | None | IN_PROGRESS | d329ffbd-1356-44bb-a5d6-b4a5115b8fd8 |
| 2 | Public Pages & Forms | Redesign Home landing page, Login form, Register form, and Contact support form components. | 1 | PLANNED | |
| 3 | Customer Workspace | Redesign Customer Dashboard, Transaction History list/filters, and User Profile. | 1 | PLANNED | |
| 4 | Loan Workspace | Redesign Apply for Loan form, My Loans, and Loan Repayment Schedule. | 1 | PLANNED | |
| 5 | Admin Workspace | Redesign Admin Dashboard tabs (approvals, users, accounts, transactions, health, analytics, logs), Loan Products Management, and Loan Decisions. | 1 | PLANNED | |
| 6 | Verification & Polish | Pass 100% of E2E tests, run unit tests, and perform adversarial coverage hardening (Phase 2). | E2E, 2, 3, 4, 5 | PLANNED | |

## Interface Contracts
Since this is a visual redesign (CSS stylesheets and HTML templates only), the component TypeScript code, services, models, and routes remain unchanged. The CSS custom variables in `styles.css` serve as the global design tokens/variables.
The HTML templates interface with the TS logic via:
- Input/Output data bindings (e.g. `[accounts]`, `(transfer)`)
- Form control bindings (e.g. `formControlName`, `[formGroup]`)
- Template reference variables and event handlers

## Code Layout
All source code files reside in `frontend/src/`:
- `frontend/src/styles.css` - Global styling tokens and variables
- `frontend/src/app/app.css` - App component styles (router-outlet fade transitions)
- `frontend/src/app/app.html` - App root component layout
- `frontend/src/app/shared/navbar/` - Navbar component files
- `frontend/src/app/pages/` - Home landing page and Contact page
- `frontend/src/app/auth/` - Login and Register page
- `frontend/src/app/dashboard/` - Customer Dashboard
- `frontend/src/app/transactions/` - Transaction History
- `frontend/src/app/budget/` - Budget Dashboard
- `frontend/src/app/bills/` - Bills Management
- `frontend/src/app/rewards/` - Rewards Management
- `frontend/src/app/insights/` - Insights Charts
- `frontend/src/app/user/` - User Profile
- `frontend/src/app/loans/` - Loan views (Apply, My Loans, Repayment Schedule)
- `frontend/src/app/admin/` - Admin views (Dashboard, Loan Products, Decisions)
