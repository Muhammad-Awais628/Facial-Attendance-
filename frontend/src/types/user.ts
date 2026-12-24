export type UserRole =
    | "student"
    | "teacher"
    | "admin";

export interface User {
    id: number;
    full_name: string;
    email: string;
    role: UserRole;
    is_active: boolean;
}

export interface UserListResponse {
    total: number;
    users: User[];
}

export interface StudentCreateData {
    full_name: string;
    email: string;
    password: string;
    registration_number: string;
    department_id: number;
    program_id: number;
    section_id: number | null;
}

export interface TeacherCreateData {
    full_name: string;
    email: string;
    password: string;
    employee_id: string;
    department_id: number;
}

export interface UserUpdateData {
    full_name: string;
}

export interface UserStatusUpdateData {
    is_active: boolean;
}