export interface BillRequest {
  billerName: string;
  amount: number;
  dueDate: string;
}

export interface BillResponse {
  id: number;
  billerName: string;
  amount: number;
  dueDate: string;
  status: string;
  remindMe: boolean;
  createdAt: string;
}

export interface BillStatusUpdate {
  status: string;
  accountId?: number;
}
