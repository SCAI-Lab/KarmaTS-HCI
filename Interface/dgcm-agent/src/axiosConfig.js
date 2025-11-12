import axios from 'axios';

const apiClient = axios.create({
  baseURL: process.env.VUE_APP_API_BASE_URL || 'http://localhost:5001/api',
  // other settings
});

console.log('API Base URL:', apiClient.defaults.baseURL);

export default apiClient;