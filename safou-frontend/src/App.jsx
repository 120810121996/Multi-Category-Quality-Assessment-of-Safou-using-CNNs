import { Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "./auth/ProtectedRoute";
import Layout from "./components/Layout";
import ClassifyPage from "./pages/ClassifyPage";
import DashboardPage from "./pages/DashboardPage";
import HistoryPage from "./pages/HistoryPage";
import LoginPage from "./pages/LoginPage";
import UsersPage from "./pages/UsersPage";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute><Layout /></ProtectedRoute>}>
        <Route index element={<ClassifyPage />} />
        <Route path="historique" element={<HistoryPage />} />
        <Route path="admin" element={<ProtectedRoute role="admin"><DashboardPage /></ProtectedRoute>} />
        <Route path="admin/utilisateurs" element={<ProtectedRoute role="admin"><UsersPage /></ProtectedRoute>} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
