import {
    createContext,
    useContext,
    useState,
    useEffect,
    type ReactNode
} from "react";

import api from "../services/api";

export interface AuthUser {
    id: number;
    full_name: string;
    email: string;
    role: string;
    is_active: boolean;
}

interface AuthContextType {
    user: AuthUser | null;
    loading: boolean;
    login: (
        email: string,
        password: string,
        role: string
    ) => Promise<AuthUser>;
    logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(
    undefined
);

interface AuthProviderProps {
    children: ReactNode;
}

export function AuthProvider({
    children
}: AuthProviderProps) {
    const [user, setUser] = useState<AuthUser | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function loadUser() {
            const token = sessionStorage.getItem("access_token");
            if (!token) {
                setLoading(false);
                return;
            }
            try {
                const response = await api.get<AuthUser>(
                    "/api/auth/me"
                );
                setUser(response.data);
            } catch {
                sessionStorage.removeItem("access_token");
                setUser(null);
            } finally {
                setLoading(false);
            }
        }
        loadUser();
    }, []);

    async function login(
        email: string,
        password: string,
        role: string
    ): Promise<AuthUser> {
        const response = await api.post(
            "/api/auth/login",
            {
                email,
                password,
                role
            }
        );
        const token = response.data.access_token;
        const authenticatedUser: AuthUser = response.data.user;
        sessionStorage.setItem("access_token", token);
        setUser(authenticatedUser);
        return authenticatedUser;
    }

    function logout() {
        sessionStorage.removeItem("access_token");
        setUser(null);
    }

    return (
        <AuthContext.Provider
            value={{
                user,
                loading,
                login,
                logout
            }}
        >
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error(
            "useAuth must be used inside AuthProvider"
        );
    }
    return context;
}