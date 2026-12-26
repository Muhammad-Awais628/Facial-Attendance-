export interface Timetable {
    id: number;
    course_offering_id: number;
    day_of_week: number;
    start_time: string;
    end_time: string;
    grace_period_minutes: number;
    room_number: string | null;
    effective_start_date: string;
    effective_end_date: string | null;
    is_active: boolean;
}

export interface TimetableCreate {
    course_offering_id: number;
    day_of_week: number;
    start_time: string;
    end_time: string;
    grace_period_minutes: number;
    room_number: string;
    effective_start_date: string;
    effective_end_date: string | null;
}

export interface ScheduleException {
    id: number;
    timetable_id: number;
    exception_date: string;
    exception_type: "cancelled" | "rescheduled";
    replacement_start_time: string | null;
    replacement_end_time: string | null;
    reason: string;
}

export interface ScheduleExceptionCreate {
    timetable_id: number;
    exception_date: string;
    exception_type: "cancelled" | "rescheduled";
    replacement_start_time: string | null;
    replacement_end_time: string | null;
    reason: string;
}

export interface AttendanceSession {
    id: number;
    course_offering_id: number;
    session_date: string;
    start_time: string;
    end_time: string | null;
    status: "scheduled" | "active" | "completed" | "cancelled";
    timetable_id: number | null;
    grace_period_minutes: number;
    creation_source: "system" | "teacher";
}