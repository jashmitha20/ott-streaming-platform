import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();

  return (
    <header className="navbar">
      <div className="navbar__brand">OTTFLIX</div>
      <nav className="navbar__links">
        <Link to="/">Home</Link>
        <Link to="/profile">Profile</Link>
      </nav>
      <div className="navbar__user">
        <span>{user?.name}</span>
        <button onClick={logout}>Logout</button>
      </div>
    </header>
  );
}
