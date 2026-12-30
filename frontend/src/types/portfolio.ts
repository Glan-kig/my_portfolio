import type { Skill } from "./skill";
import type { Education } from "./education";
import type { Experience } from "./experience";
import type { Hobby } from "./hobby";
import type { Project } from "./project";
import type { Language } from "./language";
import type { Certification } from "./certification";

export interface PortfolioPublic {
  id: number;
  first_name: string;
  last_name: string;
  title: string | null;
  bio: string | null;
  contact_email: string | null;
  location: string | null;
  avatar_url: string | null;
  cv_url: string | null;
  url_github: string | null;
  url_linkedin: string | null;
  updated_at: string;
  experiences: Experience[];
  projects: Project[];
  skills: Skill[];
  languages: Language[];
  hobbies: Hobby[];
  educations: Education[];
  certifications: Certification[];
}