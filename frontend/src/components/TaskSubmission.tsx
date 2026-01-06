/**
 * Task Submission Component
 * Allows users to enter natural language task descriptions
 */

import React, { useState } from 'react';
import { taskApi } from '../services/api';
import { TaskSubmissionRequest } from '../types';

interface TaskSubmissionProps {
  onTaskSubmitted: (jobId: string) => void;
}

const TaskSubmission: React.FC<TaskSubmissionProps> = ({ onTaskSubmitted }) => {
  const [taskDescription, setTaskDescription] = useState('');
  const [autoApprove, setAutoApprove] = useState(false);
  const [dryRun, setDryRun] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const exampleTasks = [
    'Create an interface called "Customer Dashboard" with KPI cards showing revenue and orders',
    'Create a KPI dashboard showing total revenue, number of orders, and customer satisfaction',
    'Create a multi-step onboarding form with 3 steps',
    'Create an expression rule called "CalculateDiscount" that takes price and returns discounted price',
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      const request: TaskSubmissionRequest = {
        task_description: taskDescription,
        auto_approve: autoApprove,
        dry_run: dryRun,
      };

      const response = await taskApi.submit(request);
      onTaskSubmitted(response.job_id);
      setTaskDescription('');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to submit task');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleExampleClick = (example: string) => {
    setTaskDescription(example);
  };

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Submit New Task</h2>

      <form onSubmit={handleSubmit} style={styles.form}>
        <div style={styles.formGroup}>
          <label style={styles.label}>Task Description</label>
          <textarea
            value={taskDescription}
            onChange={(e) => setTaskDescription(e.target.value)}
            placeholder="Describe what you want to build in natural language..."
            rows={6}
            style={styles.textarea}
            required
            minLength={10}
          />
          <div style={styles.helpText}>
            Describe the Appian object you want to create or modify in plain English.
          </div>
        </div>

        <div style={styles.examplesSection}>
          <div style={styles.examplesTitle}>Example Tasks:</div>
          {exampleTasks.map((example, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handleExampleClick(example)}
              style={styles.exampleButton}
            >
              {example}
            </button>
          ))}
        </div>

        <div style={styles.optionsRow}>
          <label style={styles.checkbox}>
            <input
              type="checkbox"
              checked={dryRun}
              onChange={(e) => setDryRun(e.target.checked)}
            />
            <span style={styles.checkboxLabel}>Dry Run Mode</span>
          </label>

          <label style={styles.checkbox}>
            <input
              type="checkbox"
              checked={autoApprove}
              onChange={(e) => setAutoApprove(e.target.checked)}
            />
            <span style={styles.checkboxLabel}>Auto-Approve (Skip Review)</span>
          </label>
        </div>

        {error && <div style={styles.error}>{error}</div>}

        <button type="submit" disabled={isSubmitting} style={styles.submitButton}>
          {isSubmitting ? 'Submitting...' : 'Submit Task'}
        </button>
      </form>
    </div>
  );
};

const styles = {
  container: {
    padding: '20px',
    maxWidth: '800px',
    margin: '0 auto',
  } as React.CSSProperties,
  title: {
    fontSize: '24px',
    fontWeight: 'bold',
    marginBottom: '20px',
    color: '#333',
  } as React.CSSProperties,
  form: {
    display: 'flex',
    flexDirection: 'column' as const,
    gap: '20px',
  },
  formGroup: {
    display: 'flex',
    flexDirection: 'column' as const,
    gap: '8px',
  },
  label: {
    fontWeight: '600',
    color: '#555',
  } as React.CSSProperties,
  textarea: {
    padding: '12px',
    fontSize: '14px',
    border: '1px solid #ddd',
    borderRadius: '4px',
    fontFamily: 'inherit',
    resize: 'vertical' as const,
  },
  helpText: {
    fontSize: '12px',
    color: '#666',
  } as React.CSSProperties,
  examplesSection: {
    padding: '15px',
    backgroundColor: '#f5f5f5',
    borderRadius: '4px',
  } as React.CSSProperties,
  examplesTitle: {
    fontSize: '13px',
    fontWeight: '600',
    marginBottom: '10px',
    color: '#555',
  } as React.CSSProperties,
  exampleButton: {
    display: 'block',
    width: '100%',
    textAlign: 'left' as const,
    padding: '8px 12px',
    marginBottom: '8px',
    backgroundColor: 'white',
    border: '1px solid #ddd',
    borderRadius: '4px',
    cursor: 'pointer',
    fontSize: '13px',
    color: '#333',
  } as React.CSSProperties,
  optionsRow: {
    display: 'flex',
    gap: '20px',
  } as React.CSSProperties,
  checkbox: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    cursor: 'pointer',
  } as React.CSSProperties,
  checkboxLabel: {
    fontSize: '14px',
    color: '#555',
  } as React.CSSProperties,
  error: {
    padding: '10px',
    backgroundColor: '#fee',
    color: '#c33',
    borderRadius: '4px',
    fontSize: '14px',
  } as React.CSSProperties,
  submitButton: {
    padding: '12px 24px',
    backgroundColor: '#007bff',
    color: 'white',
    border: 'none',
    borderRadius: '4px',
    fontSize: '16px',
    fontWeight: '600',
    cursor: 'pointer',
  } as React.CSSProperties,
};

export default TaskSubmission;
