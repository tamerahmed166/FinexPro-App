import axios from 'axios'

const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
})

// Request Interceptor
apiClient.interceptors.request.use((config) => {
    const token = localStorage.getItem('token')
    if (token && !config.url.includes('/auth/login')) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
}, (error) => {
    return Promise.reject(error)
})

// Response Interceptor for Auth & Error Handling
apiClient.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config

        if (error.response && error.response.status === 401 && !originalRequest._retry) {
            // Check if we should ignore 401 for login requests
            if (originalRequest.url.includes('/auth/login')) {
                return Promise.reject(error)
            }

            originalRequest._retry = true

            // For now, clear session and redirect. 
            // Future: Implement call to /auth/refresh here
            localStorage.removeItem('token')
            localStorage.removeItem('user')

            if (window.location.pathname !== '/login') {
                window.location.href = '/login?expired=true'
            }
        }

        return Promise.reject(error)
    }
)

export default apiClient
