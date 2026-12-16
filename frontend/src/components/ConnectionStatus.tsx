import { useEffect, useState } from "react";
import api from "../services/api"
import "./ConnectionStatus.css"

interface DatabaseResponse {
    status: string,
    database: string,
    message: string
}

function ConnectionStatus() {
    const [backendStatus, setBackendStatus] = useState("Checking..")
    const [databaseStatus, setDatabaseStatus] = useState("checking..")
    const [databaseName, setDatabaseName] = useState("")
    const [error, setError] = useState("")

    useEffect(() => {
        const checkConnection = async () => {
            try {
                const backendResponse = await api.get("/api/health")
                setBackendStatus(backendResponse.data.backend)

                const databaseResponse = await api.get<DatabaseResponse>("/api/database-test")
                setDatabaseStatus(databaseResponse.data.status)
                setDatabaseName(databaseResponse.data.database || "")
                setError("")
            }
            catch (error) {
                console.log(error)
                setBackendStatus("Failed")
                setDatabaseStatus("Failed")
                setError("Unable to connect with database or backend.")
            }
        }
        checkConnection()
    }, [])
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
            {!error && (
                backendStatus === "Running" && databaseStatus === "Connected" && (
                    <p className="connection-success">
                        FaceAttend connected successfully!
                    </p>
                )
            )}


        </div>
    )
}
export default ConnectionStatus