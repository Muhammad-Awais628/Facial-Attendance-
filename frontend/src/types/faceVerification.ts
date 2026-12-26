export interface VerificationChallengeResponse {
    challenge_id: string;
    action: string;
    instruction: string;
    expires_in_seconds: number;
}

export interface VerificationSession {
    session_id: number;
    course_offering_id: number;
    session_date: string;
    start_time: string;
    end_time: string;
    status: string;
}

export interface FaceVerificationResponse {
    success: boolean;
    verified: boolean;
    message: string;
    student_id: number;
    session_id: number;
    distance: number | null;
    threshold: number;
    liveness_passed: boolean;
    attempt_id: number;
}