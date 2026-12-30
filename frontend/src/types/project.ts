import type { Skill } from "./skill";

export interface Project {
  id: number;
  profile_id: number;
  experience_id: number | null;
  name: string;
  slug: string;
  description: string;
  image_url: string | null;
  url_github: string | null;
  url_deploy: string | null;
  is_featured: boolean;
  skills: Skill[];
  created_at: string;
  updated_at: string;
}