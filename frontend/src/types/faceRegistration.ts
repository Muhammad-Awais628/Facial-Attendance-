export interface FaceConsentResponse {
    consent_given: boolean;
    consent_version: string;
}

export interface FaceStatusResponse {
    registered: boolean;
    status: string;
    sample_count: number;
    consent_given: boolean;
}

export interface FaceRegistrationResponse {
    success: boolean;
    message: string;
    sample_count: number;
    status: string;
}

export interface FaceWithdrawalResponse {
    success: boolean;
    message: string;
}

export interface FaceConsentResponse {
    consent_given: boolean;
    consent_version: string;
}


export interface FaceStatusResponse {
    registered: boolean;
    status: string;
    sample_count: number;
    consent_given: boolean;
}


export interface FaceRegistrationResponse {
    success: boolean;
    message: string;
    sample_count: number;
    status: string;
}


export interface FaceWithdrawalResponse {
    success: boolean;
    message: string;
}


export interface FaceChallengeResponse {
    challenge_id: string;
    action: string;
    instruction: string;
    expires_in_seconds: number;
}