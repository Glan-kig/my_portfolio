export interface Certification {
  id: number;
  profile_id: number;
  name: string;
  issuer: string;
  issue_date: string;
  expiration_date: string | null;
  credential_id: string | null;
  credential_url: string | null;
  file_url: string | null;
}