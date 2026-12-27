import { useEffect, useState, type MouseEvent, type ReactNode } from "react";
import "./AuthLayout.css";

interface AuthLayoutProps {
    children: ReactNode;
}

function AuthLayout({
    children
}: AuthLayoutProps) {
    const [time, setTime] = useState(() => new Date());

    useEffect(() => {
        const timer = window.setInterval(() => setTime(new Date()), 1000);
        return () => window.clearInterval(timer);
    }, []);

    // The eyes follow the pointer across the dark stage.
    function look(event: MouseEvent<HTMLElement>) {
        const box = event.currentTarget.getBoundingClientRect();
        const x = ((event.clientX - box.left) / box.width - 0.5) * 16;
        const y = ((event.clientY - box.top) / box.height - 0.5) * 12;
        event.currentTarget.style.setProperty("--look-x", `${x}px`);
        event.currentTarget.style.setProperty("--look-y", `${y}px`);
    }

    return (
        <main className="auth-layout">
            <section className="auth-brand" onMouseMove={look}>
                <header className="auth-brand-bar">
                    <span className="auth-dot" />
                    <span>University Attendance System</span>
                </header>

                <div className="auth-figure" aria-hidden="true">
                    <div className="crt">
                        <div className="crt-bezel">
                            <div className="crt-screen">
                                <div className="crt-eyes">
                                    <i />
                                    <i />
                                </div>
                                <div className="crt-laser" />
                                <span className="crt-time">
                                    {time.toLocaleTimeString("en-GB")}
                                </span>
                            </div>
                        </div>
                        <div className="crt-label">
                            <span>FaceAttend</span>
                            <span className="auth-dot" />
                        </div>
                    </div>
                    <svg className="auth-cables" viewBox="0 0 420 220">
                        <path d="M52 28C12 42 4 110 38 152S128 164 152 108M52 60C24 88 22 145 76 178S162 150 178 104M138 104C128 175 166 218 212 192S260 140 272 104M368 42C406 60 412 132 368 168S286 160 268 104M368 74C394 102 386 162 338 188" />
                    </svg>
                    <svg className="auth-body" viewBox="0 0 360 190">
                        <defs>
                            <linearGradient id="knit" x1="0" y1="0" x2="1" y2="1">
                                <stop offset="0" stopColor="#d4d4d8" />
                                <stop offset="0.35" stopColor="#71717a" />
                                <stop offset="1" stopColor="#09090b" />
                            </linearGradient>
                        </defs>
                        <path fill="url(#knit)" d="M128 0H232V48C232 62 244 74 268 82C314 96 344 128 356 190H4C16 128 46 96 92 82C116 74 128 62 128 48Z" />
                        <rect x="122" y="16" width="116" height="34" rx="10" fill="url(#knit)" stroke="#ffffff40" />
                    </svg>
                </div>

                <div className="auth-brand-footer">
                    <h1>FaceAttend</h1>
                    <p>Smart university attendance management powered by facial recognition.</p>
                </div>
            </section>

            <section className="auth-content">
                {children}
            </section>
        </main>
    );
}

export default AuthLayout;
