import { useEffect, useRef, useState } from "react";
import { confirmDialog } from "../../components/feedback/feedback";
import faceRegistrationService from "../../services/faceRegistrationService";

import type {
    FaceStatusResponse,
    FaceChallengeResponse
} from "../../types/faceRegistration";

import "./FaceRegistration.css";


const FaceRegistration = () => {

    const videoRef = useRef<HTMLVideoElement | null>(null);
    const canvasRef = useRef<HTMLCanvasElement | null>(null);
    const streamRef = useRef<MediaStream | null>(null);

    const [status, setStatus] = useState<FaceStatusResponse | null>(null);

    const [consentChecked, setConsentChecked] = useState(false);
    const [consentGiven, setConsentGiven] = useState(false);

    const [cameraOpen, setCameraOpen] = useState(false);
    const [loading, setLoading] = useState(false);

    const [message, setMessage] = useState("");
    const [error, setError] = useState("");

    const [challenge, setChallenge] = useState<FaceChallengeResponse | null>(null);

    const [frames, setFrames] = useState<Blob[]>([]);

    useEffect(() => {

        loadStatus();

        return () => {

            streamRef.current?.getTracks().forEach(
                track => track.stop()
            );

            streamRef.current = null;
        };

    }, []);


    // Attach the camera only after the video element has rendered.
    useEffect(() => {

        if (
            !cameraOpen ||
            !streamRef.current ||
            !videoRef.current
        ) {
            return;
        }

        const video = videoRef.current;

        video.srcObject = streamRef.current;

        const startPlayback = async () => {

            try {

                await video.play();

            } catch (error) {

                console.error(
                    "Video playback error:",
                    error
                );

                setError(
                    "Camera started, but video playback failed."
                );

            }

        };

        if (video.readyState >= 1) {

            startPlayback();

        } else {

            video.onloadedmetadata = startPlayback;

        }

        return () => {
            video.onloadedmetadata = null;
        };

    }, [cameraOpen]);


    const loadStatus = async () => {

        try {

            const consent = await faceRegistrationService.getConsent();

            setConsentGiven(
                consent.consent_given
            );

            const faceStatus = await faceRegistrationService.getFaceStatus();

            setStatus(faceStatus);

        } catch {

            setError(
                "Could not load face registration status."
            );

        }

    };


    const giveConsent = async () => {

        setError("");
        setMessage("");

        try {

            await faceRegistrationService.giveConsent();

            setConsentGiven(true);

            setMessage(
                "Biometric consent recorded successfully."
            );

            await loadStatus();

        } catch {

            setError(
                "Could not record consent."
            );

        }

    };


    const startCamera = async () => {

        setError("");
        setMessage("");

        if (!consentGiven) {

            setError(
                "Give biometric consent before opening the camera."
            );

            return;
        }

        if (!consentChecked) {

            setError(
                "Please confirm that you understand the enrollment process."
            );

            return;
        }

        try {

            const stream = await navigator.mediaDevices.getUserMedia({

                video: {
                    facingMode: "user",

                    width: {
                        ideal: 640
                    },

                    height: {
                        ideal: 480
                    }
                },

                audio: false

            });

            streamRef.current = stream;

            setCameraOpen(true);

            setFrames([]);
            setChallenge(null);

        } catch {

            setError(
                "Camera access failed. Allow webcam permission and try again."
            );

        }

    };


    const stopCamera = () => {

        if (streamRef.current) {

            streamRef.current.getTracks().forEach(
                track => track.stop()
            );

            streamRef.current = null;

        }

        if (videoRef.current) {
            videoRef.current.srcObject = null;
        }

        setCameraOpen(false);

        setChallenge(null);
        setFrames([]);

    };


    const captureFrame = async (): Promise<Blob | null> => {

        const video = videoRef.current;
        const canvas = canvasRef.current;

        if (!video || !canvas) {
            return null;
        }

        if (
            video.videoWidth === 0 ||
            video.videoHeight === 0
        ) {
            return null;
        }

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const context = canvas.getContext("2d");

        if (!context) {
            return null;
        }

        context.drawImage(
            video,
            0,
            0,
            canvas.width,
            canvas.height
        );

        return new Promise(resolve => {

            canvas.toBlob(
                blob => resolve(blob),
                "image/jpeg",
                0.9
            );

        });

    };


    const wait = (milliseconds: number) => {

        return new Promise(resolve => {
            setTimeout(resolve, milliseconds);
        });

    };


    const startChallenge = async () => {

        setError("");
        setMessage("");
        setFrames([]);

        try {

            const response =
                await faceRegistrationService.createChallenge();

            setChallenge(response);

            setMessage(
                "Challenge received. Follow the instruction shown below."
            );

        } catch (error: any) {

            setError(
                error.response?.data?.detail ||
                "Could not start liveness verification."
            );

        }

    };


    const captureLivenessSequence = async () => {

        if (!challenge) {

            setError(
                "Start the liveness challenge first."
            );

            return;
        }

        setError("");
        setMessage("");
        setLoading(true);

        try {

            const capturedFrames: Blob[] = [];

            // Capture 18 frames over approximately 3.6 seconds.
            for (let i = 0; i < 18; i++) {

                const frame = await captureFrame();

                if (!frame) {

                    throw new Error(
                        "Could not capture a camera frame."
                    );

                }

                capturedFrames.push(frame);

                await wait(200);

            }

            setFrames(capturedFrames);

            setMessage(
                "Camera sequence captured. You can now submit it for verification."
            );

        } catch (error: any) {

            setError(
                error.message ||
                "Camera capture failed."
            );

        } finally {

            setLoading(false);

        }

    };


    const submitEnrollment = async () => {
        if (!challenge?.challenge_id) {
            setError("Please start the face verification challenge first.");
            return;
        }

        if (frames.length === 0) {
            setError("Please capture your face images first.");
            return;
        }

        setLoading(true);
        setError("");

        try {
            const response = await faceRegistrationService.registerFace(
                challenge.challenge_id,
                frames
            );

            setMessage(response.message);

            stopCamera();

            await loadStatus();

        } catch (error: any) {
            console.error("Face enrollment error:", error);

            const detail = error.response?.data?.detail;

            if (Array.isArray(detail)) {
                setError(
                    detail.map((item: any) => item.msg).join(", ")
                );
            } else if (typeof detail === "string") {
                setError(detail);
            } else {
                setError(
                    error.message || "Face enrollment failed."
                );
            }

        } finally {
            setLoading(false);
        }
    };


    const withdrawFace = async () => {

        setError("");
        setMessage("");

        const confirmed = await confirmDialog(
            "Are you sure you want to withdraw biometric enrollment?",
            "Withdraw"
        );

        if (!confirmed) {
            return;
        }

        try {

            const response =
                await faceRegistrationService.withdrawFace();

            setMessage(
                response.message
            );

            await loadStatus();

        } catch {

            setError(
                "Could not withdraw face enrollment."
            );

        }

    };


    return (

        <div className="face-registration-page">

            <div className="face-registration-card">

                <h1>Live Face Enrollment</h1>

                <p className="face-registration-description">
                    Register your face using the live camera.
                    Uploaded pictures and gallery images are not accepted.
                </p>


                {status && (

                    <div className="face-registration-status">

                        <p>
                            <strong>Registration status:</strong>{" "}
                            {status.status}
                        </p>

                        <p>
                            <strong>Samples:</strong>{" "}
                            {status.sample_count}
                        </p>

                        <p>
                            <strong>Consent:</strong>{" "}
                            {consentGiven ? "Given" : "Not given"}
                        </p>

                    </div>

                )}


                {!consentGiven && (

                    <div className="face-consent-section">

                        <h2>Biometric Consent</h2>

                        <p>
                            FaceAttend will process your facial biometric
                            data for identity verification and attendance
                            purposes. Your biometric data is sensitive and
                            must be handled under the university's approved
                            privacy and retention policy.
                        </p>

                        <button
                            type="button"
                            onClick={giveConsent}
                        >
                            Give Consent
                        </button>

                    </div>

                )}


                {consentGiven && (

                    <div className="face-consent-section">

                        <label className="face-consent-checkbox">

                            <input
                                type="checkbox"
                                checked={consentChecked}
                                onChange={event =>
                                    setConsentChecked(
                                        event.target.checked
                                    )
                                }
                            />

                            I understand that enrollment uses my live webcam
                            and requires multiple face samples.

                        </label>

                    </div>

                )}


                {!cameraOpen && consentGiven && (

                    <button
                        type="button"
                        className="face-primary-button"
                        onClick={startCamera}
                        disabled={status?.registered}
                    >
                        Open Live Camera
                    </button>

                )}


                {cameraOpen && (

                    <div className="face-camera-section">

                        <h2>Camera Verification</h2>

                        <video
                            ref={videoRef}
                            className="face-camera-video"
                            autoPlay
                            muted
                            playsInline
                        />

                        <canvas
                            ref={canvasRef}
                            className="face-camera-canvas"
                        />


                        {!challenge && (

                            <button
                                type="button"
                                onClick={startChallenge}
                                disabled={loading}
                            >
                                Start Liveness Challenge
                            </button>

                        )}


                        {challenge && (

                            <div className="face-challenge-section">

                                <h3>Follow this instruction</h3>

                                <p className="face-challenge-text">
                                    {challenge.instruction}
                                </p>

                                <p>
                                    Challenge expires in{" "}
                                    {challenge.expires_in_seconds} seconds.
                                </p>

                                {frames.length === 0 && (

                                    <button
                                        type="button"
                                        onClick={captureLivenessSequence}
                                        disabled={loading}
                                    >
                                        {loading
                                            ? "Capturing..."
                                            : "Capture Liveness Sequence"}
                                    </button>

                                )}

                            </div>

                        )}


                        <p>
                            Captured frames: {frames.length}
                        </p>


                        {frames.length >= 12 && (

                            <button
                                type="button"
                                className="face-primary-button"
                                onClick={submitEnrollment}
                                disabled={loading}
                            >
                                {loading
                                    ? "Verifying..."
                                    : "Submit Face Enrollment"}
                            </button>

                        )}


                        <button
                            type="button"
                            className="face-secondary-button"
                            onClick={stopCamera}
                            disabled={loading}
                        >
                            Stop Camera
                        </button>

                    </div>

                )}


                {status?.registered && (

                    <button
                        type="button"
                        className="face-danger-button"
                        onClick={withdrawFace}
                    >
                        Withdraw Face Enrollment
                    </button>

                )}


                {message && (

                    <p className="face-success-message">
                        {message}
                    </p>

                )}


                {error && (

                    <p className="face-error-message">
                        {error}
                    </p>

                )}

            </div>

        </div>

    );

};


export default FaceRegistration;