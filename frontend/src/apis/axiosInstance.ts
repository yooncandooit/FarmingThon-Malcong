import axios from 'axios';

const axiosInstance = axios.create({
  baseURL: '/',
  timeout: 15_000,
});

export default axiosInstance;
