import {
    useEffect,
    useRef,
    useState
} from "react";

import faceVerificationService from "../../services/faceVerificationService";
import studentAttendanceService from "../../services/studentAttendanceService";

import type {
    VerificationSession,
    VerificationChallengeResponse,
    FaceVerificationResponse
} from "../../types/faceVerification";

import "./FaceVerification.css";

import type {
    MarkAttendanceResponse
} from "../../types/studentAttendance";

const FaceVerification = () => {

    const videoRef = useRef<HTMLVideoElement | null>(null);
    const canvasRef = useRef<HTMLCanvasElement | null>(null);
    const streamRef = useRef<MediaStream | null>(null);

    const [sessions, setSessions] = useState<VerificationSession[]>([]);
    const [selectedSession, setSelectedSession] = useState("");

    const [cameraOpen, setCameraOpen] = useState(false);
    const [challenge, setChallenge] =
        useState<VerificationChallengeResponse | null>(null);

    const [frames, setFrames] = useState<Blob[]>([]);

    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState("");
    const [error, setError] = useState("");

    const [result, setResult] =
        useState<FaceVerificationResponse | null>(null);

    const [attendanceResult, setAttendanceResult] =
        useState<MarkAttendanceResponse | null>(null);


    useEffect(() => {

        loadSessions();

        return () => {

            streamRef.current?.getTracks().forEach(
                track => track.stop()
            );

        };

    }, []);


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

        const playVideo = async () => {

            try {
                await video.play();
            } catch {
                setError(
                    "Camera started but video playback failed."
                );
            }

        };

        if (video.readyState >= 1) {
            playVideo();
        } else {
            video.onloadedmetadata = playVideo;
        }

        return () => {
            video.onloadedmetadata = null;
        };

    }, [cameraOpen]);


    const loadSessions = async () => {

        try {

            const response =
                await faceVerificationService.getActiveSessions();

            setSessions(response);

        } catch {

            setError(
                "Could not load active attendance sessions."
            );

        }

    };


    const startCamera = async () => {

        setError("");
        setMessage("");
        setResult(null);

        if (!selectedSession) {

            setError(
                "Select an active attendance session first."
            );

            return;
        }

        try {

            const stream =
                await navigator.mediaDevices.getUserMedia({

                    video: {
                        facingMode: "user",
                        width: { ideal: 640 },
                        height: { ideal: 480 }
                    },

                    audio: false

                });

            streamRef.current = stream;

            setCameraOpen(true);
            setFrames([]);
            setChallenge(null);

        } catch {

            setError(
                "Camera access failed. Allow webcam permission."
            );

        }

    };


    const stopCamera = () => {

        streamRef.current?.getTracks().forEach(
            track => track.stop()
        );

        streamRef.current = null;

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

        setLoading(true);
        setError("");
        setMessage("");
        setFrames([]);
        setResult(null);

        try {

            const response =
                await faceVerificationService.createChallenge();

            setChallenge(response);

            setMessage(
                "Follow the liveness instruction shown below."
            );

        } catch (error: any) {

            setError(
                error.response?.data?.detail ||
                "Could not start liveness verification."
            );

        } finally {

            setLoading(false);

        }

    };


    const captureSequence = async () => {

        if (!challenge) {

            setError(
                "Start the liveness challenge first."
            );

            return;
        }

        setLoading(true);
        setError("");
        setMessage("");

        try {

            const capturedFrames: Blob[] = [];

            // Capture 18 webcam frames over about 3.6 seconds.
            for (let i = 0; i < 18; i++) {

                const frame = await captureFrame();

                if (!frame) {

                    throw new Error(
                        "Could not capture a webcam frame."
                    );

                }

                capturedFrames.push(frame);

                await wait(200);

            }

            setFrames(capturedFrames);

            setMessage(
                "Frames captured. Submit them for identity verification."
            );

        } catch (error: any) {

            setError(
                error.message ||
                "Webcam capture failed."
            );

        } finally {

            setLoading(false);

        }

    };


    const submitVerification = async () => {

        if (!selectedSession) {

            setError(
                "Select an attendance session."
            );

            return;
        }

        if (!challenge) {

            setError(
                "Start the liveness challenge first."
            );

            return;
        }

        if (frames.length < 12) {

            setError(
                "Capture the webcam sequence first."
            );

            return;
        }

        setLoading(true);
        setError("");
        setMessage("");
        setResult(null);

        try {

            const response =
                await faceVerificationService.verifyFace(
                    Number(selectedSession),
                    challenge.challenge_id,
                    frames
                );

            setResult(response);
            setMessage(response.message);

            stopCamera();

        } catch (error: any) {

            setError(
                error.response?.data?.detail ||
                "Face verification failed."
            );

        } finally {

            setLoading(false);

        }

    };

    const markAttendanceNow = async () => {

        if (!result || !result.verified) {
            setError(
                "Successful face verification is required."
            );
            return;
        }

        setLoading(true);
        setError("");

        try {

            const response =
                await studentAttendanceService.markAttendance(
                    result.session_id,
                    result.attempt_id
                );

            setAttendanceResult(response);

        } catch (error: any) {

            setError(
                error.response?.data?.detail ||
                "Could not mark attendance."
            );

        } finally {

            setLoading(false);

        }

    };

    return (

        <main className="face-verification-page">

            <section className="face-verification-card">

                <h1>Live Face Verification</h1>

                <p>
                    Verify your enrolled identity using the live webcam.
                    Uploaded images and gallery pictures are not accepted.
                </p>


                <label htmlFor="verification-session">
                    Active Attendance Session
                </label>

                <select
                    id="verification-session"
                    value={selectedSession}
                    onChange={event =>
                        setSelectedSession(event.target.value)
                    }
                    disabled={cameraOpen}
                >

                    <option value="">
                        Select a session
                    </option>

                    {sessions.map(session => (

                        <option
                            key={session.session_id}
                            value={session.session_id}
                        >
                            Session #{session.session_id}
                            {" | "}
                            Offering #{session.course_offering_id}
                            {" | "}
                            {session.session_date}
                        </option>

                    ))}

                </select>


                {!cameraOpen && (

                    <button
                        type="button"
                        onClick={startCamera}
                        disabled={!selectedSession || loading}
                    >
                        Open Live Camera
                    </button>

                )}


                {cameraOpen && (

                    <section className="verification-camera-section">

                        <h2>Webcam</h2>

                        <video
                            ref={videoRef}
                            className="verification-video"
                            autoPlay
                            muted
                            playsInline
                        />

                        <canvas
                            ref={canvasRef}
                            className="verification-canvas"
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

                            <section className="verification-challenge">

                                <h3>Follow the instruction</h3>

                                <p>
                                    {challenge.instruction}
                                </p>

                                <p>
                                    Expires in{" "}
                                    {challenge.expires_in_seconds} seconds.
                                </p>

                                {frames.length === 0 && (

                                    <button
                                        type="button"
                                        onClick={captureSequence}
                                        disabled={loading}
                                    >
                                        {loading
                                            ? "Capturing..."
                                            : "Capture Live Frames"}
                                    </button>

                                )}

                            </section>

                        )}


                        <p>
                            Captured Frames: {frames.length}
                        </p>


                        {frames.length >= 12 && (

                            <button
                                type="button"
                                onClick={submitVerification}
                                disabled={loading}
                            >
                                {loading
                                    ? "Verifying..."
                                    : "Verify My Face"}
                            </button>

                        )}


                        <button
                            type="button"
                            className="verification-stop-button"
                            onClick={stopCamera}
                            disabled={loading}
                        >
                            Stop Camera
                        </button>

                    </section>

                )}


                {result && (

                    <section
                        className={
                            result.verified
                                ? "verification-result success"
                                : "verification-result failure"
                        }
                    >

                        <h2>
                            {result.verified
                                ? "Identity Verified"
                                : "Identity Not Verified"}
                        </h2>

                        <p>
                            {result.message}
                        </p>

                        <p>
                            Distance: {result.distance}
                        </p>

                        <p>
                            Match Threshold: {result.threshold}
                        </p>

                        <p>
                            Attempt ID: {result.attempt_id}
                        </p>
                        {result.verified && !attendanceResult && (

                            <button
                                type="button"
                                onClick={markAttendanceNow}
                                disabled={loading}
                            >
                                {loading
                                    ? "Marking Attendance..."
                                    : "Mark Attendance"}
                            </button>

                        )}
                    </section>

                )}
                {attendanceResult && (

                    <section className="verification-result success">

                        <h2>Attendance Marked Successfully!</h2>

                        <p>
                            Your attendance has been recorded.
                        </p>

                        <pre>
                            {JSON.stringify(
                                attendanceResult,
                                null,
                                2
                            )}
                        </pre>

                    </section>

                )}

                {message && (
                    <p className="verification-success-message">
                        {message}
                    </p>
                )}


                {error && (
                    <p className="verification-error-message">
                        {error}
                    </p>
                )}

            </section>

        </main>

    );

};


export default FaceVerification;