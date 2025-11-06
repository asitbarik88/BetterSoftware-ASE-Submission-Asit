import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

// Task API calls
export const taskAPI = {
  getAllTasks: () => axios.get(`${API_BASE_URL}/tasks`),
  getTaskById: (taskId) => axios.get(`${API_BASE_URL}/tasks/${taskId}`),
  createTask: (taskData) => axios.post(`${API_BASE_URL}/tasks`, taskData),
  updateTask: (taskId, taskData) => axios.put(`${API_BASE_URL}/tasks/${taskId}`, taskData),
  deleteTask: (taskId) => axios.delete(`${API_BASE_URL}/tasks/${taskId}`),
};

// Comment API calls
export const commentAPI = {
  getComments: (taskId) => axios.get(`${API_BASE_URL}/tasks/${taskId}/comments`),
  getCommentById: (taskId, commentId) => axios.get(`${API_BASE_URL}/tasks/${taskId}/comments/${commentId}`),
  createComment: (taskId, commentData) => axios.post(`${API_BASE_URL}/tasks/${taskId}/comments`, commentData),
  updateComment: (taskId, commentId, commentData) => axios.put(`${API_BASE_URL}/tasks/${taskId}/comments/${commentId}`, commentData),
  deleteComment: (taskId, commentId) => axios.delete(`${API_BASE_URL}/tasks/${taskId}/comments/${commentId}`),
};
