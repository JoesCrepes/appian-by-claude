/**
 * Main App Component
 */

import React, { useState } from 'react';
import TaskSubmission from './components/TaskSubmission';
import TaskStatusComponent from './components/TaskStatus';
import Dashboard from './components/Dashboard';
import './App.css';

type View = 'home' | 'dashboard';

function App() {
  const [view, setView] = useState<View>('home');
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [jobHistory, setJobHistory] = useState<string[]>([]);

  const handleTaskSubmitted = (jobId: string) => {
    setCurrentJobId(jobId);
    setJobHistory([jobId, ...jobHistory]);
  };

  const handleTaskComplete = () => {
    // Could show a notification or update UI
    console.log('Task completed');
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🤖 Appian Assistant</h1>
        <p className="App-subtitle">AI-Powered Appian Development</p>

        <nav className="App-nav">
          <button
            className={view === 'home' ? 'active' : ''}
            onClick={() => setView('home')}
          >
            Submit Task
          </button>
          <button
            className={view === 'dashboard' ? 'active' : ''}
            onClick={() => setView('dashboard')}
          >
            Dashboard
          </button>
        </nav>
      </header>

      <main className="App-main">
        {view === 'home' && (
          <>
            <TaskSubmission onTaskSubmitted={handleTaskSubmitted} />

            {currentJobId && (
              <div className="task-status-section">
                <h2>Current Task</h2>
                <TaskStatusComponent jobId={currentJobId} onComplete={handleTaskComplete} />
              </div>
            )}

            {jobHistory.length > 1 && (
              <div className="job-history">
                <h3>Recent Tasks</h3>
                {jobHistory.slice(1, 6).map((jobId) => (
                  <button
                    key={jobId}
                    onClick={() => setCurrentJobId(jobId)}
                    className="history-button"
                  >
                    {jobId}
                  </button>
                ))}
              </div>
            )}
          </>
        )}

        {view === 'dashboard' && <Dashboard />}
      </main>

      <footer className="App-footer">
        <p>Appian Assistant v0.1.0 | Built with ❤️ using Claude Code</p>
      </footer>
    </div>
  );
}

export default App;
