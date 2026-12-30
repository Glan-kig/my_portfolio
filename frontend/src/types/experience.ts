export type ExperienceType =
  | "internship"
  | "full_time"
  | "part_time"
  | "freelance"
  | "other";


export interface Experience {
  id: number;
  profile_id: number;
  company_name: string;
  role: string;
  type: ExperienceType;
  location: string | null;
  start_date: string;
  end_date: string | null;
  description: string | null;
  created_at: string;
  updated_at: string;
}