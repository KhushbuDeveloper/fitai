import axios from 'axios';

// Points at the Django backend built in Parts 1-2 (NOT Prisma — plain Django REST Framework).
// Set VITE_API_BASE_URL in frontend/.env.local (e.g. http://localhost:8000/api) to use a local backend.
// Without it, the admin talks to the deployed Render backend.
export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL || 'https://fitai-1tsh.onrender.com/api';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

// ---- Typed helpers for each Django endpoint ----

export interface FitUser {
  id: string;
  phone: string;
  name: string | null;
  age: number | null;
  weight_kg: number | null;
  height_cm: number | null;
  goal: string | null;
  plan: 'free' | 'premium';
  onboarded: boolean;
  created_at: string;
}

export interface Exercise {
  id: string;
  name: string;
  category: string;
  difficulty: string | null;
  calories_burn: number | null;
  steps: string[];
  benefits: string[];
}

export interface YogaItem {
  id: string;
  name: string;
  category: string;
  duration_min: number | null;
  benefits: string[];
}

export interface DietPlanItem {
  id: string;
  name: string;
  category: string;
  meal_type: string | null;
  calories: number | null;
}

export const UsersAPI = {
  list: () => api.get<FitUser[]>('/users/'),
  get: (phone: string) => api.get<FitUser>(`/users/${phone}/`),
  create: (data: Partial<FitUser>) => api.post<FitUser>('/users/', data),
};

export const ExercisesAPI = {
  list: () => api.get<Exercise[]>('/exercises/'),
  create: (data: Partial<Exercise>) => api.post<Exercise>('/exercises/', data),
  remove: (id: string) => api.delete(`/exercises/${id}/`),
};

export const YogaAPI = {
  list: () => api.get<YogaItem[]>('/yoga/'),
};

export const DietPlansAPI = {
  list: () => api.get<DietPlanItem[]>('/diet-plans/'),
};
