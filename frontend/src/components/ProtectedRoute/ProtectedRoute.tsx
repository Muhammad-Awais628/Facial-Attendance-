import {
    Navigate,
    Outlet
} from "react-router-dom";

import AppShell from "../../layouts/AppShell/AppShell";

import { useAuth } from "../../context/AuthContext";

interface ProtectedRouteProps {
    allowedRoles: string[];
}

function ProtectedRoute({
    allowedRoles
}: ProtectedRouteProps) {
    const { user, loading } = useAuth();

    if (loading) {
        return (
            <div className="protected-loading">
                Checking authentication...
            </div>
        );
    }
    if (!user) {
        return <Navigate to="/login" replace />;
    }

    if (!allowedRoles.includes(user.role)) {
        return <Navigate to="/unauthorized" replace />;
    }

    return (
        <AppShell>
            <Outlet />
        </AppShell>
    );
}

export default ProtectedRoute;