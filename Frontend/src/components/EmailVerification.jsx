// Créez un nouveau composant EmailVerification.jsx
import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../lib/AuthContext';

const EmailVerification = () => {
    const { uid, token } = useParams();
    const { verifyEmail } = useAuth();
    const navigate = useNavigate();

    useEffect(() => {
        const verify = async () => {
            const success = await verifyEmail(uid, token);
            if (success) {
                navigate('/login', { state: { message: 'Email vérifié avec succès' } });
            }
        };
        verify();
    }, [uid, token]);

    return <div>Vérification de votre email...</div>;
};

export default EmailVerification;