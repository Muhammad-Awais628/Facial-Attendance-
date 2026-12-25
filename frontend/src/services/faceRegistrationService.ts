
import api from "./api";

import type {
    FaceConsentResponse,
    FaceStatusResponse,
    FaceRegistrationResponse,
    FaceWithdrawalResponse,
    FaceChallengeResponse
} from "../types/faceRegistration";


const getConsent = async (): Promise<FaceConsentResponse> => {

    const response = await api.get(
        "/api/student/face/consent"
    );

    return response.data;
};


const giveConsent = async () => {

    const response = await api.post(
        "/api/student/face/consent"
    );

    return response.data;
};


const getFaceStatus = async (): Promise<FaceStatusResponse> => {

    const response = await api.get(
        "/api/student/face/status"
    );

    return response.data;
};


const createChallenge = async (): Promise<FaceChallengeResponse> => {

    const response = await api.post(
        "/api/student/face/challenge"
    );

    return response.data;
};


export const registerFace = async (
    challengeId: string,
    frames: Blob[]
): Promise<FaceRegistrationResponse> => {

    const formData = new FormData();

    formData.append("challenge_id", challengeId);

    frames.forEach((frame, index) => {

        if (!(frame instanceof Blob)) {
            throw new Error(
                `Frame ${index + 1} is not a valid image Blob.`
            );
        }

        formData.append(
            "frames",
            frame,
            `frame_${index + 1}.jpg`
        );

    });

    const response = await api.post(
        "/api/student/face/register",
        formData
    );

    return response.data;
};


const withdrawFace = async (): Promise<FaceWithdrawalResponse> => {

    const response = await api.post(
        "/api/student/face/withdraw"
    );

    return response.data;
};


const faceRegistrationService = {

    getConsent,
    giveConsent,
    getFaceStatus,
    createChallenge,
    registerFace,
    withdrawFace

};

export default faceRegistrationService;
