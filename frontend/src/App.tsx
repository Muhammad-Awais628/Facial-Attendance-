import {
    BrowserRouter,
    Routes,
    Route,
    Navigate
} from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";

import Login from "./pages/Login/Login";
import StudentDashboard from "./pages/StudentDashboard/StudentDashboard";
import TeacherDashboard from "./pages/TeacherDashboard/TeacherDashboard";
import AdminDashboard from "./pages/AdminDashboard/AdminDashboard";
import UserManagement from "./pages/admin/UserManagement";
import AcademicManagement from "./pages/admin/AcademicManagement";

import Unauthorized from "./pages/Unauthorized/Unauthorized";
import ProtectedRoute from "./components/ProtectedRoute/ProtectedRoute";
import TimetableManagement from "./pages/admin/TimetableManagement";
import FaceRegistration from "./pages/student/FaceRegistration";
import FaceVerification from "./pages/student/FaceVerification";


function App() {
    return (
        <BrowserRouter>
            <AuthProvider>
                <Routes>

                    {/* Default Route */}
                    <Route
                        path="/"
                        element={<Navigate to="/login" replace />}
                    />

                    {/* Login */}
                    <Route
                        path="/login"
                        element={<Login />}
                    />

                    {/* Student Routes */}
                    <Route
                        element={
                            <ProtectedRoute allowedRoles={["student"]} />
                        }
                    >
                        <Route
                            path="/student"
                            element={<StudentDashboard />}
                        />
                        <Route
                            path="/student/face-registration"
                            element={<FaceRegistration />}
                        />
                        <Route
                            path="/student/face-verification"
                            element={<FaceVerification />}
                        />
                    </Route>

                    {/* Teacher Routes */}
                    <Route
                        element={
                            <ProtectedRoute allowedRoles={["teacher"]} />
                        }
                    >
                        <Route
                            path="/teacher"
                            element={<TeacherDashboard />}
                        />
                    </Route>

                    {/* Admin Routes */}
                    <Route
                        element={
                            <ProtectedRoute allowedRoles={["admin"]} />
                        }
                    >
                        <Route
                            path="/admin"
                            element={<AdminDashboard />}
                        />

                        <Route
                            path="/admin/users"
                            element={<UserManagement />}
                        />

                        <Route
                            path="/admin/academic-management"
                            element={<AcademicManagement />}
                        />
                        <Route
                            path="/admin/timetable"
                                element={<TimetableManagement />}
                        />
                    </Route>

                    {/* Unauthorized */}
                    <Route
                        path="/unauthorized"
                        element={<Unauthorized />}
                    />

                    {/* Unknown Routes */}
                    <Route
                        path="*"
                        element={<Navigate to="/login" replace />}
                    />

                </Routes>
            </AuthProvider>
        </BrowserRouter>
    );
}

export default App;
