export interface Education {
  id: number;
  profile_id: number;
  institution: string;
  degree: string;
  field: string | null;
  start_date: string;
  end_date: string | null;
  description: string | null;
}