import React, { useState } from 'react';
import ssoService from '../services/ssoService';

interface Application {
    name: string;
    url: string;
}

interface SSOButtonProps {
    application: Application;
    children?: React.ReactNode;
    className?: string;
    onSuccess?: (application: Application) => void;
    onError?: (error: unknown, application: Application) => void;
}

const SSOButton: React.FC<SSOButtonProps> = ({
    application,
    children,
    className = '',
    onSuccess,
    onError
}) => {
    const [loading, setLoading] = useState<boolean>(false);

    const handleSSOLogin = async () => {
        setLoading(true);

        try {
            await ssoService.performSSO(application.url, { redirectPath: '/' });

            if (onSuccess) {
                onSuccess(application);
            }

        } catch (error) {
            console.error(`SSO failed for ${application.name}:`, error);

            if (onError) {
                onError(error, application);
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <button
            onClick={handleSSOLogin}
            disabled={loading}
            className={`inline-flex items-center px-3 py-1 bg-green-600 text-white text-sm rounded hover:bg-green-700 disabled:opacity-50 ${className}`}
            title={`SSO Login to ${application.name}`}
        >
            {loading ? (
                <span className="animate-spin">⟳</span>
            ) : (
                children || 'SSO Login'
            )}
        </button>
    );
};

export default SSOButton;
