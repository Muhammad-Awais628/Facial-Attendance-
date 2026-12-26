export interface AttendanceSessionOption {
    session_id: number;
    course_offering_id: number;
    course_code: string;
    course_name: string;
    session_date: string;
    start_time: string;
    end_time: string;
    status: string;
    grace_period_minutes: number;
}

export interface MarkAttendanceRequest {
    verification_attempt_id: number;
}

export interface MarkAttendanceResponse {
    success: boolean;
    message: string;
    attendance_id: number;
    student_id: number;
    session_id: number;
    status: "present" | "late";
    attendance_method: string;
    marked_at: string;
}

export interface AttendanceRecord {
    attendance_id: number;
    session_id: number;
    course_offering_id: number;
    course_code: string;
    course_name: string;
    session_date: string;
    status: "present" | "late" | "absent" | "excused";
    attendance_method: string;
    marked_at: string;
    remarks: string | null;
}

export interface AttendanceSummary {
    course_offering_id: number;
    course_code: string;
    course_name: string;
    total_sessions: number;
    present_count: number;
    late_count: number;
    absent_count: number;
    excused_count: number;
    attendance_percentage: number;
    attendance_threshold: number;
    is_defaulter: boolean;
}