import { useEffect, useState } from "react";
import api from "../services/api";
import "./ConnectionStatus.css";

interface HealthResponse {
    success: boolean;
    message: string;
}

interface DatabaseResponse {
    success: boolean;
    message: string;
    database: string;
}

function ConnectionStatus() {
    const [backendStatus, setBackendStatus] = useState("Checking...");
    const [databaseStatus, setDatabaseStatus] = useState("Checking...");
    const [databaseName, setDatabaseName] = useState("");
    const [error, setError] = useState("");

    useEffect(() => {
        async function checkConnections() {
            try {
                const backendResponse =
                    await api.get<HealthResponse>("/api/health");

                if (backendResponse.data.success) {
                    setBackendStatus("Connected");
                } else {
                    setBackendStatus("Failed");
                }

                const databaseResponse =
                    await api.get<DatabaseResponse>("/api/system/database");

                if (databaseResponse.data.success) {
                    setDatabaseStatus("Connected");
                    setDatabaseName(databaseResponse.data.database);
                    setError("");
                } else {
                    setDatabaseStatus("Failed");
                    setDatabaseName("");
                    setError("Unable to connect with database or backend.");
                }
            } catch (error) {
                console.log(error);
                setBackendStatus("Failed");
                setDatabaseStatus("Failed");
                setDatabaseName("");
                setError("Unable to connect with database or backend.");
            }
        }

        checkConnections();
    }, []);

    return (
        <div className="connection-card">
            <h2>System Connection Status</h2>

            <div className="connection-item">
                <span>Python Backend</span>
                <strong>{backendStatus}</strong>
            </div>

            <div className="connection-item">
                <span>PostgreSQL Database</span>
                <strong>{databaseStatus}</strong>
            </div>

            <div className="connection-item">
                <span>Database Name</span>
                <strong>{databaseName || "Not Connected"}</strong>
            </div>

            {error && (
                <p className="connection-error">
                    {error}
                </p>
            )}

            {!error &&
                backendStatus === "Connected" &&
                databaseStatus === "Connected" && (
                    <p className="connection-success">
                        FaceAttend connected successfully!
                    </p>
                )}
        </div>
    );
}

export default ConnectionStatus;
