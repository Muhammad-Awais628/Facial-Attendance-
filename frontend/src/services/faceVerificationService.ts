import api from "./api";

import type {
    VerificationChallengeResponse,
    VerificationSession,
    FaceVerificationResponse
} from "../types/faceVerification";


const getActiveSessions = async (): Promise<VerificationSession[]> => {

    const response = await api.get(
        "/api/student/face-verification/sessions"
    );

    return response.data;
};


const createChallenge = async (): Promise<VerificationChallengeResponse> => {

    const response = await api.post(
        "/api/student/face-verification/challenge"
    );

    return response.data;
};


const verifyFace = async (
    sessionId: number,
    challengeId: string,
    frames: Blob[]
): Promise<FaceVerificationResponse> => {

    const formData = new FormData();

    formData.append(
        "challenge_id",
        challengeId
    );

    frames.forEach((frame, index) => {

        formData.append(
            "frames",
            frame,
            `verification_frame_${index + 1}.jpg`
        );

    });

    const response = await api.post(
        `/api/student/face-verification/verify/${sessionId}`,
        formData
    );

    return response.data;
};


const faceVerificationService = {
    getActiveSessions,
    createChallenge,
    verifyFace
};

export default faceVerificationService;