import { Navigate, Outlet, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth";
import type { Role } from "./types";
import Login from "./pages/Login";
import Student from "./pages/Student";
import Admin from "./pages/Admin";

const HOME: Record<Role, string> = {
  student: "/my-courses",
  admin: "/admin/catalogs",
};

// Route guards are only for UX: the backend enforces every permission itself.
function RequireRole({ role }: { role: Role }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== role) return <Navigate to={HOME[user.role]} replace />;
  return <Outlet />;
}

function Layout() {
  const { user, logout } = useAuth();
  return (
    <>
      <header className="topbar">
        <strong>Course Enrolment</strong>
        {user && (
          <span>
            {user.name} ({user.role}){" "}
            <button onClick={() => void logout()}>Log out</button>
          </span>
        )}
      </header>
      <main>
        <Outlet />
      </main>
    </>
  );
}

function Home() {
  const { user, loading } = useAuth();
  if (loading) return null;
  return <Navigate to={user ? HOME[user.role] : "/login"} replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Layout />}>
        <Route element={<RequireRole role="student" />}>
          <Route path="/my-courses" element={<Student />} />
        </Route>
        <Route element={<RequireRole role="admin" />}>
          <Route path="/admin/catalogs" element={<Admin />} />
        </Route>
      </Route>
      <Route path="*" element={<Home />} />
    </Routes>
  );
}
