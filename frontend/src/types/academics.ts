export interface Department {
  id: number;
  department_name: string;
  department_code: string;
}

export interface AcademicTerm {
  id: number;
  term_name: string;
  start_date: string;
  end_date: string;
  status: "upcoming" | "active" | "completed";
}

export interface Program {
  id: number;
  program_name: string;
  program_code: string;
  department_id: number;
  duration_years: number | null;
}

export interface ClassSection {
  id: number;
  section_name: string;
  program_id: number;
  semester_number: number;
  academic_term_id: number | null;
}

export interface Course {
  id: number;
  course_code: string;
  course_name: string;
  credit_hours: number;
  department_id: number | null;
  description: string | null;
}

export interface CourseOffering {
  id: number;
  course_id: number;
  teacher_id: number;
  section_id: number;
  academic_term_id: number;
  classroom: string | null;
  schedule: Record<string, unknown> | null;
  attendance_threshold: number;
}

export interface Enrollment {
  id: number;
  student_id: number;
  course_offering_id: number;
  enrollment_date: string | null;
  status: "active" | "dropped" | "completed";
}

export type AcademicModule = | "departments" | "terms" | "programs" | "sections" | "courses" | "offerings" | "enrollments";

export type AcademicRecord = | Department | AcademicTerm | Program | ClassSection | Course | CourseOffering | Enrollment;