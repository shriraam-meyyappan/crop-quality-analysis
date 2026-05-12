import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import AssessmentNew from './pages/AssessmentNew';
import History from './pages/History';

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<Layout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="assessments/new" element={<AssessmentNew />} />
        <Route path="history" element={<History />} />
      </Route>
    </Routes>
  );
}

export default App;
