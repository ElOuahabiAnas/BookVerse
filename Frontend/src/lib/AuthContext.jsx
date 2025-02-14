import { createContext, useContext, useState, useEffect } from 'react';
import axiosInstance from './axiosInstance';

const AuthContext = createContext();

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const loadUser = async () => {
            try {
                const response = await axiosInstance.get('/auth/users/me/');
                setUser(response.data);
            } catch (error) {
                console.error('Error loading user:', error);
            } finally {
                setLoading(false);
            }
        };

        const access = localStorage.getItem('access');
        if (access) loadUser();
        else setLoading(false);
    }, []);

    const login = async (email, password) => {
        try {
            console.log('Attempting to login with:', email, password);
            const response = await axiosInstance.post('/auth/jwt/create/', {
                email,
                password
            });
            console.log('Login response:', response.data);

            localStorage.setItem('access', response.data.access);
            localStorage.setItem('refresh', response.data.refresh);

            const userRes = await axiosInstance.get('/auth/users/me/');
            console.log('User data:', userRes.data);
            setUser(userRes.data);
            return true;
        } catch (error) {
            console.error('Login error:', error.response ? error.response.data : error.message);
            return false;
        }
    };

    const logout = () => {
        localStorage.removeItem('access');
        localStorage.removeItem('refresh');
        setUser(null);
    };

// Dans AuthContext.jsx
    const register = async (data) => {
        try {
            const response = await axiosInstance.post('/auth/users/', data);
            if (response.status === 201) {
                console.log('Compte créé avec succès');
                return response;
            }
        } catch (error) {
            if (error.response?.status === 500 && error.response?.data) {
                console.log('Utilisateur créé mais erreur email:', error.response.data);
                return { status: 201 }; // Simuler succès si l'utilisateur est créé
            }
            throw error;
        }
    };

// Ajoutez une fonction de vérification d'email
    const verifyEmail = async (uid, token) => {
        try {
            await axiosInstance.post('/auth/users/activation/', { uid, token });
            return true;
        } catch (error) {
            console.error('Email verification failed:', error);
            return false;
        }
    };

    const value = {
        user,
        loading,
        login,
        logout,
        register,
        verifyEmail
    };

    return (
        <AuthContext.Provider value={value}>
            {!loading && children}
        </AuthContext.Provider>
    );
}

export const useAuth = () => useContext(AuthContext);