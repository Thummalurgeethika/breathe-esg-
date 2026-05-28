import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import Login from "./routes/Login.jsx";
import Dashboard from "./routes/Dashboard.jsx";
import { getToken } from "./lib/auth.js";

function PrivateRoute({ children }) {
  const token = getToken();
  if (!token) return <Navigate to="/login" replace />;
  return children;
}

export default function App() {
  return (
    <div className="min-h-screen bg-slate-950">
      <div className="bg-grid min-h-screen">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/"
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </div>
  );
}

