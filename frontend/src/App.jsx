import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import Briefs from './pages/Briefs';
import Reports from './pages/Reports';
import { ensureAuth } from './api/client';

export default function App() {
  const [darkMode, setDarkMode] = useState(true);

  // Toggle dark class on html element
  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [darkMode]);

  // Auto-authenticate on mount
  useEffect(() => {
    ensureAuth();
  }, []);

  return (
    <Router>
      <div className={`min-h-screen ${darkMode ? 'bg-surface-950' : 'bg-gray-50'} transition-colors duration-300`}>
        <Navbar darkMode={darkMode} setDarkMode={setDarkMode} />
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/briefs" element={<Briefs />} />
            <Route path="/reports" element={<Reports />} />
          </Routes>
        </main>

        {/* Subtle footer */}
        <footer className="border-t border-white/[0.04] mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex items-center justify-between">
            <p className="text-xs text-gray-600">
              MarketBot v1.0 — Autonomous AI Marketing Automation
            </p>
            <div className="flex items-center gap-1.5 text-xs text-gray-600">
              <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
              System Operational
            </div>
          </div>
        </footer>
      </div>
    </Router>
  );
}
