import axios from "axios";

const api = axios.create({
  baseURL: "https://django-notification-system.onrender.com",
  headers: {
    "Content-Type": "application/json",
  },
});

// Token automatically attach hoga
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("authToken");

  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }

  return config;
});

export default api;

