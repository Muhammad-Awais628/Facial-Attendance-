import { useEffect, useState, type ReactNode } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import api from "../../services/api";
import { nav } from "./nav";
import "./theme.css";

function AppShell({ children }: { children: ReactNode }) {
    const { user, logout } = useAuth();
    const { pathname } = useLocation();
    // The menu remembers which page it was opened on, so it closes on navigation.
    const [openOn, setOpenOn] = useState("");
    const open = openOn === pathname;
    const role = user?.role ?? "";
    const links = nav[role] ?? [];
    const title = links.find((link) => link.to === pathname)?.label ?? "Home";

    useEffect(() => {
        document.title = `${title} | FaceAttend`;
        window.scrollTo(0, 0);
    }, [title]);

    async function handleLogout() {
        try {
            await api.post("/api/auth/logout");
        } catch {
            // Clear the local session anyway.
        }
        logout();
        window.location.href = "/login";
    }

    return (
        <div className="app-shell">
            <aside className={open ? "app-side open" : "app-side"}>
                <div className="app-brand">
                    <Link to={`/${role}`} className="app-home" aria-label="FaceAttend home">
                        <span className="app-eyes" aria-hidden="true"><i /><i /></span>
                        FaceAttend
                    </Link>
                    <button type="button" className="app-menu" aria-expanded={open} onClick={() => setOpenOn(open ? "" : pathname)}>
                        {open ? "Close" : "Menu"}
                    </button>
                </div>
                <nav>
                    <NavLink to={`/${role}`} end>Home</NavLink>
                    {links.map((link) => (
                        <NavLink key={link.to} to={link.to}>{link.label}</NavLink>
                    ))}
                </nav>
                <div className="app-user">
                    <strong>{user?.full_name}</strong>
                    <span>{user?.email}</span>
                    <button type="button" onClick={handleLogout}>Log out</button>
                </div>
            </aside>
            <div className="app-content">{children}</div>
        </div>
    );
}

export default AppShell;
