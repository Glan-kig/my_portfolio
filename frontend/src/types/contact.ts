export interface ContactPayload {
  sender_name: string;
  sender_email: string;
  subject?: string;
  message: string;
}

export interface ContactMessage extends ContactPayload {
  id: number;
  profile_id: number;
  is_read: boolean;
  created_at: string;
}