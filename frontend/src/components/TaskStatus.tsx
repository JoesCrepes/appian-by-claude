/**
 * Task Status Component
 * Displays real-time status of a submitted task
 */

import React, { useEffect, useState } from 'react';
import { taskApi } from '../services/api';
import { TaskStatusResponse, TaskStatus as TaskStatusEnum, TaskStep } from '../types';

interface TaskStatusProps {
  jobId: string;
  onComplete?: () => void;
}

const TaskStatusComponent: React.FC<TaskStatusProps> = ({ jobId, onComplete }) => {
  const [status, setStatus] = useState<TaskStatusResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isPolling, setIsPolling] = useState(true);

  useEffect(() => {
    const pollStatus = async () => {
      try {
        const response = await taskApi.getStatus(jobId);
        setStatus(response);

        // Stop polling if task is complete or failed
        if (
          response.status === TaskStatusEnum.COMPLETED ||
          response.status === TaskStatusEnum.FAILED ||
          response.status === TaskStatusEnum.REJECTED
        ) {
          setIsPolling(false);
          onComplete?.();
        }
      } catch (err: any) {
        setError(err.response?.data?.error || 'Failed to fetch status');
        setIsPolling(false);
      }
    };

    // Initial fetch
    pollStatus();

    // Poll every 2 seconds while processing
    const interval = setInterval(() => {
      if (isPolling) {
        pollStatus();
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [jobId, isPolling, onComplete]);

  if (error) {
    return <div style={styles.error}>Error: {error}</div>;
  }

  if (!status) {
    return <div style={styles.loading}>Loading...</div>;
  }

  const getStatusColor = (statusValue: TaskStatusEnum) => {
    switch (statusValue) {
      case TaskStatusEnum.COMPLETED:
        return '#28a745';
      case TaskStatusEnum.FAILED:
      case TaskStatusEnum.REJECTED:
        return '#dc3545';
      case TaskStatusEnum.AWAITING_APPROVAL:
        return '#ffc107';
      case TaskStatusEnum.PROCESSING:
        return '#007bff';
      default:
        return '#6c757d';
    }
  };

  const renderProgress = () => {
    if (!status.progress) return null;

    return (
      <div style={styles.progressSection}>
        <div style={styles.progressBar}>
          <div
            style={{
              ...styles.progressFill,
              width: `${status.progress.percentage}%`,
            }}
          />
        </div>
        <div style={styles.progressText}>
          Step {status.progress.current_step} of {status.progress.total_steps} (
          {status.progress.percentage}%)
        </div>

        <div style={styles.stepsContainer}>
          {status.progress.steps.map((step: TaskStep) => (
            <div key={step.step_number} style={styles.step}>
              <div style={styles.stepNumber}>{step.step_number}</div>
              <div style={styles.stepContent}>
                <div style={styles.stepName}>{step.step_name}</div>
                <div style={styles.stepStatus}>
                  <span
                    style={{
                      ...styles.statusBadge,
                      backgroundColor:
                        step.status === 'completed'
                          ? '#28a745'
                          : step.status === 'processing'
                          ? '#007bff'
                          : '#6c757d',
                    }}
                  >
                    {step.status}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const renderResult = () => {
    if (!status.result) return null;

    return (
      <div style={styles.resultSection}>
        <h3 style={styles.resultTitle}>
          {status.result.success ? '✓ Success' : '✗ Failed'}
        </h3>

        {status.result.intent && (
          <div style={styles.intentSection}>
            <h4>Task Intent:</h4>
            <div>Operation: {status.result.intent.operation}</div>
            <div>Object Type: {status.result.intent.object_type}</div>
            {status.result.intent.object_name && (
              <div>Object Name: {status.result.intent.object_name}</div>
            )}
            <div>Confidence: {(status.result.intent.confidence * 100).toFixed(0)}%</div>
          </div>
        )}

        {status.result.generated_code && (
          <div style={styles.codeSection}>
            <h4>Generated Code:</h4>
            <pre style={styles.codeBlock}>{status.result.generated_code.substring(0, 500)}...</pre>
          </div>
        )}

        {status.result.deployment_message && (
          <div style={styles.deploymentMessage}>{status.result.deployment_message}</div>
        )}

        {status.result.errors.length > 0 && (
          <div style={styles.errors}>
            <h4>Errors:</h4>
            {status.result.errors.map((err, idx) => (
              <div key={idx} style={styles.errorItem}>
                {err}
              </div>
            ))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h3 style={styles.jobId}>Job ID: {jobId}</h3>
        <div
          style={{
            ...styles.statusBadge,
            backgroundColor: getStatusColor(status.status),
          }}
        >
          {status.status.toUpperCase()}
        </div>
      </div>

      {renderProgress()}
      {renderResult()}

      <div style={styles.timestamps}>
        <div>Submitted: {new Date(status.submitted_at).toLocaleString()}</div>
        <div>Updated: {new Date(status.updated_at).toLocaleString()}</div>
      </div>
    </div>
  );
};

const styles = {
  container: {
    padding: '20px',
    maxWidth: '900px',
    margin: '20px auto',
    border: '1px solid #ddd',
    borderRadius: '8px',
    backgroundColor: 'white',
  } as React.CSSProperties,
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '20px',
    paddingBottom: '15px',
    borderBottom: '1px solid #eee',
  } as React.CSSProperties,
  jobId: {
    fontSize: '18px',
    margin: 0,
  } as React.CSSProperties,
  statusBadge: {
    padding: '6px 12px',
    borderRadius: '4px',
    color: 'white',
    fontWeight: '600',
    fontSize: '12px',
  } as React.CSSProperties,
  progressSection: {
    marginBottom: '20px',
  } as React.CSSProperties,
  progressBar: {
    height: '8px',
    backgroundColor: '#e9ecef',
    borderRadius: '4px',
    overflow: 'hidden',
    marginBottom: '8px',
  } as React.CSSProperties,
  progressFill: {
    height: '100%',
    backgroundColor: '#007bff',
    transition: 'width 0.3s ease',
  } as React.CSSProperties,
  progressText: {
    fontSize: '14px',
    color: '#666',
    marginBottom: '15px',
  } as React.CSSProperties,
  stepsContainer: {
    display: 'flex',
    flexDirection: 'column' as const,
    gap: '10px',
  },
  step: {
    display: 'flex',
    alignItems: 'flex-start',
    gap: '12px',
  } as React.CSSProperties,
  stepNumber: {
    width: '28px',
    height: '28px',
    borderRadius: '50%',
    backgroundColor: '#007bff',
    color: 'white',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontSize: '14px',
    fontWeight: '600',
    flexShrink: 0,
  } as React.CSSProperties,
  stepContent: {
    flex: 1,
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  } as React.CSSProperties,
  stepName: {
    fontSize: '14px',
    color: '#333',
  } as React.CSSProperties,
  stepStatus: {},
  resultSection: {
    marginTop: '20px',
    padding: '15px',
    backgroundColor: '#f8f9fa',
    borderRadius: '4px',
  } as React.CSSProperties,
  resultTitle: {
    margin: '0 0 15px 0',
    fontSize: '18px',
  } as React.CSSProperties,
  intentSection: {
    marginBottom: '15px',
    fontSize: '14px',
  } as React.CSSProperties,
  codeSection: {
    marginTop: '15px',
  } as React.CSSProperties,
  codeBlock: {
    backgroundColor: '#f4f4f4',
    padding: '12px',
    borderRadius: '4px',
    fontSize: '12px',
    overflow: 'auto',
    maxHeight: '200px',
  } as React.CSSProperties,
  deploymentMessage: {
    marginTop: '15px',
    padding: '10px',
    backgroundColor: '#d4edda',
    color: '#155724',
    borderRadius: '4px',
  } as React.CSSProperties,
  errors: {
    marginTop: '15px',
  } as React.CSSProperties,
  errorItem: {
    padding: '8px',
    backgroundColor: '#f8d7da',
    color: '#721c24',
    borderRadius: '4px',
    marginTop: '8px',
  } as React.CSSProperties,
  timestamps: {
    marginTop: '20px',
    paddingTop: '15px',
    borderTop: '1px solid #eee',
    fontSize: '12px',
    color: '#666',
    display: 'flex',
    justifyContent: 'space-between',
  } as React.CSSProperties,
  loading: {
    padding: '40px',
    textAlign: 'center' as const,
    color: '#666',
  },
  error: {
    padding: '20px',
    backgroundColor: '#f8d7da',
    color: '#721c24',
    borderRadius: '4px',
    margin: '20px',
  } as React.CSSProperties,
};

export default TaskStatusComponent;
