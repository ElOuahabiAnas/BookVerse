import axios from 'axios';

const axiosInstance = axios.create({
    baseURL: 'http://127.0.0.1:8000',
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
});

axiosInstance.interceptors.request.use(
    config => {
        const token = localStorage.getItem('access');
        if (token) {
            config.headers['Authorization'] = `JWT ${token}`;
        }
        return config;
    },
    error => {
        return Promise.reject(error);
    }
);

axiosInstance.interceptors.response.use(
    response => response,
    error => {
        const originalRequest = error.config;

        if (error.response.status === 401 && !originalRequest._retry) {
            originalRequest._retry = true;
            const refresh = localStorage.getItem('refresh');

            if (refresh) {
                return axiosInstance
                    .post('/auth/jwt/refresh/', { refresh })
                    .then(res => {
                        localStorage.setItem('access', res.data.access);
                        originalRequest.headers['Authorization'] = `JWT ${res.data.access}`;
                        return axiosInstance(originalRequest);
                    })
                    .catch(err => {
                        localStorage.removeItem('access');
                        localStorage.removeItem('refresh');
                        window.location.href = '/login';
                    });
            }
        }
        return Promise.reject(error);
    }
);

export default axiosInstance;