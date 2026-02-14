import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Landing from './pages/Landing';
import LoginNew from './pages/LoginNew';
import RegisterNew from './pages/RegisterNew';
import DashboardNew from './pages/DashboardNew';
import ProjectsNew from './pages/ProjectsNew';
import ProjectDetailsNew from './pages/ProjectDetailsNew';
import ProtectedRoute from './components/ProtectedRoute';

function App() {
    return (
        <BrowserRouter>
            <Toaster
                position="top-right"
                toastOptions={{
                    duration: 3000,
                    style: {
                        background: '#ffffff',
                        color: '#111827',
                        border: '1px solid #e5e7eb',
                        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
                    },
                    success: {
                        iconTheme: {
                            primary: '#10b981',
                            secondary: '#fff',
                        },
                    },
                    error: {
                        iconTheme: {
                            primary: '#ef4444',
                            secondary: '#fff',
                        },
                    },
                }}
            />

            <Routes>
                <Route path="/" element={<Landing />} />
                <Route path="/login" element={<LoginNew />} />
                <Route path="/register" element={<RegisterNew />} />
                <Route
                    path="/dashboard"
                    element={
                        <ProtectedRoute>
                            <DashboardNew />
                        </ProtectedRoute>
                    }
                />
                <Route
                    path="/projects"
                    element={
                        <ProtectedRoute>
                            <ProjectsNew />
                        </ProtectedRoute>
                    }
                />
                <Route
                    path="/project/:projectId"
                    element={
                        <ProtectedRoute>
                            <ProjectDetailsNew />
                        </ProtectedRoute>
                    }
                />
            </Routes>
        </BrowserRouter>
    );
}

export default App;
