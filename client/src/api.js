import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api',
});

export const reportIssue = (formData) => api.post('/complaints', formData);
export const getAllComplaints = () => api.get('/complaints');
export const getStudentComplaints = (name) => api.get(`/complaints/student/${name}`);
export const updateComplaint = (id, data) => api.patch(`/complaints/${id}`, data);
export const getStats = () => api.get('/stats');
export const submitFeedback = (id, data) => api.post(`/complaints/${id}/feedback`, data);
export const analyzeImage = (formData) => api.post('/analyze-image', formData);

export default api;
