import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from '../lib/axiosInstance';

const ActivationPage = () => {
    const { uid, token } = useParams();
    const navigate = useNavigate();

    useEffect(() => {
        const activateAccount = async () => {
            try {
                await axios.post('/auth/users/activation/', { uid, token });
                alert('Compte activé avec succès !');
                navigate('/login');
            } catch (error) {
                alert('Erreur lors de l\'activation du compte');
                navigate('/register');
            }
        };

        activateAccount();
    }, [uid, token, navigate]);

    return <div>Activation en cours...</div>;
};

export default ActivationPage;