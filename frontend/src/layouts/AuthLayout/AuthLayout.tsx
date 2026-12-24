import type { ReactNode } from "react";
import "./AuthLayout.css";

interface AuthLayoutProps {
    children: ReactNode;
}

function AuthLayout({
    children
}: AuthLayoutProps) {
    return (
        <main className="auth-layout">
            <section className="auth-brand">
                <div className="auth-brand-content">
                    <div className="auth-logo">
                        FA
                    </div>
                    <h1>FaceAttend</h1>
                    <p>Smart university attendance management powered by facial recognition.
                    </p>
                </div>
                <div className="auth-brand-footer">
                    University Attendance System
                </div>
            </section>

            <section className="auth-content">
                {children}
            </section>
        </main>
    );
}

export default AuthLayout;