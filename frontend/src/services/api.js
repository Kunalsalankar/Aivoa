import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 600000,
  headers: { 'Content-Type': 'application/json' },
});

export const extractFromDocument = async (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/complaints/extract/document', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 600000,
    onUploadProgress: (e) => {
      if (onProgress && e.total) {
        onProgress(Math.round((e.loaded / e.total) * 30));
      }
    },
  });
  return response.data;
};

export const extractFromText = async (text) => {
  const response = await api.post('/complaints/extract/text', { text }, { timeout: 600000 });
  return response.data;
};

export const saveComplaint = async (data) => {
  const response = await api.post('/complaints/', data);
  return response.data;
};

export const updateComplaint = async (id, data) => {
  const response = await api.put(`/complaints/${id}`, data);
  return response.data;
};

export const getComplaints = async () => {
  const response = await api.get('/complaints/');
  return response.data;
};

export const checkDuplicates = async (data) => {
  const response = await api.post('/complaints/check-duplicates', data);
  return response.data;
};

export const sendChatMessage = async (message, complaintContext, complaintId) => {
  const response = await api.post('/complaints/chat', {
    message,
    complaint_context: complaintContext,
    complaint_id: complaintId,
  });
  return response.data;
};

export default api;
