export type SkillLevel = 
    | "beginner" 
    | "intermediate" 
    | "advanced" 
    | "expert";

export interface Skill {
  id: number;
  profile_id: number;
  name: string;
  category: string | null;
  level: SkillLevel;
}