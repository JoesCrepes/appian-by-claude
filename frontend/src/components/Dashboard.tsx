/**
 * Dashboard Component
 * Displays architecture summary and object listing
 */

import React, { useEffect, useState } from 'react';
import { architectureApi, objectApi } from '../services/api';
import { ArchitectureSummary, ObjectListResponse } from '../types';

const Dashboard: React.FC = () => {
  const [summary, setSummary] = useState<ArchitectureSummary | null>(null);
  const [objects, setObjects] = useState<ObjectListResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [summaryData, objectsData] = await Promise.all([
        architectureApi.getSummary(),
        objectApi.list(),
      ]);

      setSummary(summaryData);
      setObjects(objectsData);
      setError(null);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div style={styles.loading}>Loading dashboard...</div>;
  }

  if (error) {
    return <div style={styles.error}>Error: {error}</div>;
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Architecture Dashboard</h2>

      {/* Summary Cards */}
      {summary && (
        <div style={styles.summaryGrid}>
          <div style={styles.card}>
            <div style={styles.cardTitle}>Total Objects</div>
            <div style={styles.cardValue}>{summary.total_objects}</div>
          </div>

          {Object.entries(summary.objects_by_type).map(([type, count]) => (
            <div key={type} style={styles.card}>
              <div style={styles.cardTitle}>{type.replace('_', ' ')}</div>
              <div style={styles.cardValue}>{count}</div>
            </div>
          ))}
        </div>
      )}

      {/* Object List */}
      {objects && objects.objects.length > 0 && (
        <div style={styles.objectsSection}>
          <h3 style={styles.sectionTitle}>Recent Objects</h3>
          <div style={styles.objectsList}>
            {objects.objects.slice(0, 10).map((obj) => (
              <div key={obj.uuid} style={styles.objectItem}>
                <div style={styles.objectHeader}>
                  <span style={styles.objectName}>{obj.name}</span>
                  <span style={styles.objectType}>{obj.object_type}</span>
                </div>
                {obj.description && (
                  <div style={styles.objectDescription}>{obj.description}</div>
                )}
                <div style={styles.objectMeta}>
                  <span>Dependencies: {obj.dependencies_count}</span>
                  <span>Dependents: {obj.dependents_count}</span>
                  <span>Modified: {new Date(obj.last_modified).toLocaleDateString()}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {objects && objects.objects.length === 0 && (
        <div style={styles.emptyState}>
          <p>No objects found in the architecture index.</p>
          <p>Submit a task to create your first Appian object!</p>
        </div>
      )}
    </div>
  );
};

const styles = {
  container: {
    maxWidth: '1000px',
    margin: '0 auto',
  } as React.CSSProperties,
  title: {
    fontSize: '28px',
    fontWeight: 'bold',
    marginBottom: '30px',
    color: '#333',
    textAlign: 'center' as const,
  },
  summaryGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '20px',
    marginBottom: '40px',
  } as React.CSSProperties,
  card: {
    backgroundColor: 'white',
    padding: '20px',
    borderRadius: '8px',
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
    textAlign: 'center' as const,
  },
  cardTitle: {
    fontSize: '14px',
    color: '#666',
    marginBottom: '10px',
    textTransform: 'capitalize' as const,
  } as React.CSSProperties,
  cardValue: {
    fontSize: '32px',
    fontWeight: 'bold',
    color: '#667eea',
  } as React.CSSProperties,
  objectsSection: {
    backgroundColor: 'white',
    padding: '30px',
    borderRadius: '8px',
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
  } as React.CSSProperties,
  sectionTitle: {
    fontSize: '20px',
    fontWeight: 'bold',
    marginBottom: '20px',
    color: '#333',
  } as React.CSSProperties,
  objectsList: {
    display: 'flex',
    flexDirection: 'column' as const,
    gap: '15px',
  },
  objectItem: {
    padding: '15px',
    border: '1px solid #e9ecef',
    borderRadius: '6px',
    transition: 'box-shadow 0.2s',
  } as React.CSSProperties,
  objectHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '8px',
  } as React.CSSProperties,
  objectName: {
    fontSize: '16px',
    fontWeight: '600',
    color: '#333',
  } as React.CSSProperties,
  objectType: {
    padding: '4px 8px',
    backgroundColor: '#e7e7ff',
    color: '#667eea',
    borderRadius: '4px',
    fontSize: '12px',
    fontWeight: '600',
    textTransform: 'uppercase' as const,
  } as React.CSSProperties,
  objectDescription: {
    fontSize: '14px',
    color: '#666',
    marginBottom: '8px',
  } as React.CSSProperties,
  objectMeta: {
    display: 'flex',
    gap: '15px',
    fontSize: '12px',
    color: '#999',
  } as React.CSSProperties,
  emptyState: {
    textAlign: 'center' as const,
    padding: '60px 20px',
    backgroundColor: 'white',
    borderRadius: '8px',
    color: '#666',
  } as React.CSSProperties,
  loading: {
    textAlign: 'center' as const,
    padding: '60px 20px',
    fontSize: '18px',
    color: '#666',
  },
  error: {
    padding: '20px',
    backgroundColor: '#f8d7da',
    color: '#721c24',
    borderRadius: '8px',
    textAlign: 'center' as const,
  } as React.CSSProperties,
};

export default Dashboard;
