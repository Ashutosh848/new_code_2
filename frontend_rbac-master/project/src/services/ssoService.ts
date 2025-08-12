import axios, { AxiosInstance, AxiosRequestConfig } from 'axios';

const API_BASE_URL: string = (() => {
    try {
        return process.env.REACT_APP_API_URL || 'http://localhost:8000';
    } catch {
        return 'http://localhost:8000';
    }
})();

class SSOService {
    private axios: AxiosInstance;

    constructor() {
        this.axios = axios.create({
            baseURL: API_BASE_URL,
            withCredentials: true,
        });

        // Add auth token to requests
        this.axios.interceptors.request.use(
            (config: AxiosRequestConfig) => {
                const token = localStorage.getItem('access_token');
                if (token && config.headers) {
                    config.headers.Authorization = `Bearer ${token}`;
                }
                return config;
            },
            (error) => Promise.reject(error)
        );
    }

    async generateSSOToken(targetUrl: string): Promise<any> {
        try {
            console.log('Generating SSO token for:', targetUrl);
            const response = await this.axios.post('/api/sso/generate-token/', {
                target_url: targetUrl
            });
            console.log('SSO token generated:', response.data);
            return response.data;
        } catch (error) {
            console.error('Failed to generate SSO token:', error);
            throw error;
        }
    }

    constructSSOUrl(childAppUrl: string, ssoToken: string, redirectPath: string = '/'): string {
        const url = new URL('/api/sso/consume/', childAppUrl);
        url.searchParams.append('token', ssoToken);
        url.searchParams.append('next', redirectPath);
        return url.toString();
    }

    async performSSO(
        childAppUrl: string, 
        options: { silent?: boolean; redirectPath?: string } = {}
    ): Promise<any> {
        const { silent = false, redirectPath = '/' } = options;
        
        try {
            // Generate SSO token
            const tokenData = await this.generateSSOToken(childAppUrl);
            
            // Construct SSO URL
            const ssoUrl = this.constructSSOUrl(childAppUrl, tokenData.sso_token, redirectPath);
            
            console.log('SSO URL:', ssoUrl);
            
            if (silent) {
                return this.performSilentSSO(ssoUrl);
            } else {
                // Open in new tab
                window.open(ssoUrl, '_blank');
                return { success: true };
            }
        } catch (error) {
            console.error('SSO failed:', error);
            throw error;
        }
    }

    performSilentSSO(ssoUrl: string): Promise<{ success: boolean }> {
        return new Promise((resolve, reject) => {
            const iframe = document.createElement('iframe');
            iframe.style.display = 'none';
            iframe.src = ssoUrl;
            
            const timeout = setTimeout(() => {
                document.body.removeChild(iframe);
                reject(new Error('SSO timeout'));
            }, 10000);
            
            iframe.onload = () => {
                clearTimeout(timeout);
                document.body.removeChild(iframe);
                resolve({ success: true });
            };
            
            iframe.onerror = () => {
                clearTimeout(timeout);
                document.body.removeChild(iframe);
                reject(new Error('SSO failed'));
            };
            
            document.body.appendChild(iframe);
        });
    }
}

export default new SSOService();
