export type LanguageLevel = 
    | "beginner" 
    | "intermediate" 
    | "advanced" 
    | "expert";

export interface Language {
  id: number;
  profile_id: number;
  name: string;
  level: LanguageLevel;
}  