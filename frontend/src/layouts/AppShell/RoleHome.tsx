import { Link } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { nav } from "./nav";

function RoleHome() {
    const { user } = useAuth();

    return (
        <main className="home">
            <h1>Welcome, {user?.full_name}</h1>
            <p>What would you like to do?</p>
            <div className="home-list">
                {(nav[user?.role ?? ""] ?? []).map((link) => (
                    <Link key={link.to} to={link.to}>
                        <strong>{link.label}</strong>
                        <span>{link.hint}</span>
                    </Link>
                ))}
            </div>
        </main>
    );
}

export default RoleHome;
