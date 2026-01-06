/**
 * API client for Appian Assistant backend
 */

import axios from 'axios';
import {
  TaskSubmissionRequest,
  TaskSubmissionResponse,
  TaskStatusResponse,
  ApprovalRequest,
  ObjectListResponse,
  ArchitectureSummary,
} from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Task endpoints
export const taskApi = {
  submit: async (request: TaskSubmissionRequest): Promise<TaskSubmissionResponse> => {
    const response = await apiClient.post('/tasks', request);
    return response.data;
  },

  getStatus: async (jobId: string): Promise<TaskStatusResponse> => {
    const response = await apiClient.get(`/tasks/${jobId}`);
    return response.data;
  },

  approve: async (jobId: string, request: ApprovalRequest): Promise<any> => {
    const response = await apiClient.post(`/tasks/${jobId}/approve`, request);
    return response.data;
  },

  delete: async (jobId: string): Promise<void> => {
    await apiClient.delete(`/tasks/${jobId}`);
  },
};

// Object endpoints
export const objectApi = {
  list: async (objectType?: string): Promise<ObjectListResponse> => {
    const response = await apiClient.get('/objects', {
      params: { object_type: objectType },
    });
    return response.data;
  },

  getDetail: async (identifier: string): Promise<any> => {
    const response = await apiClient.get(`/objects/${identifier}`);
    return response.data;
  },

  getImpact: async (identifier: string): Promise<any> => {
    const response = await apiClient.get(`/objects/${identifier}/impact`);
    return response.data;
  },
};

// Architecture endpoints
export const architectureApi = {
  getSummary: async (): Promise<ArchitectureSummary> => {
    const response = await apiClient.get('/architecture/summary');
    return response.data;
  },

  getStats: async (): Promise<any> => {
    const response = await apiClient.get('/architecture/stats');
    return response.data;
  },

  getPatterns: async (): Promise<any> => {
    const response = await apiClient.get('/architecture/patterns');
    return response.data;
  },
};

export default apiClient;
