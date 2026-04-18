import axios from 'axios'

const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL,
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json',
    },
})

const refreshClient = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL,
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json',
    },
})

/** وعد تحديث واحد مشترك (تعيين متزامن قبل أي await) */
let refreshPromise = null

function skipAuthHeader(url) {
    if (!url) return false
    return (
        url.includes('/auth/login') ||
        url.includes('/auth/register') ||
        url.includes('/auth/refresh')
    )
}

// Request Interceptor
apiClient.interceptors.request.use((config) => {
    const token = localStorage.getItem('token')
    if (token && !skipAuthHeader(config.url)) {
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
            if (skipAuthHeader(originalRequest.url)) {
                return Promise.reject(error)
            }

            originalRequest._retry = true

            try {
                if (!refreshPromise) {
                    refreshPromise = refreshClient
                        .post('/auth/refresh', {})
                        .finally(() => {
                            refreshPromise = null
                        })
                }
                const res = await refreshPromise
                const { access_token } = res.data
                if (access_token) {
                    localStorage.setItem('token', access_token)
                }
                originalRequest.headers.Authorization = `Bearer ${access_token}`
                return apiClient(originalRequest)
            } catch {
                localStorage.removeItem('token')
                localStorage.removeItem('user')

                if (window.location.pathname !== '/login') {
                    window.location.href = '/login?expired=true'
                }
                return Promise.reject(error)
            }
        }

        return Promise.reject(error)
    }
)

export default apiClient
