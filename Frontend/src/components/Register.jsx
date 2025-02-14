import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../lib/AuthContext';
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { motion } from 'framer-motion';

const Register = () => {
    const [formData, setFormData] = useState({
        email: '',
        username: '',  // Ajout du username
        password: '',
        re_password: '',
        first_name: '',
        last_name: ''
    });
    const [error, setError] = useState('');
    const [successMessage, setSuccessMessage] = useState('');
    const { register } = useAuth();
    const navigate = useNavigate();

// Ajoutez la validation du mot de passe
    const validatePassword = (password) => {
        return password.length >= 8 &&
            /[A-Z]/.test(password) &&
            /[0-9]/.test(password) &&
            /[!@#$%^&*]/.test(password);
    };

// Modifiez handleSubmit
    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!validatePassword(formData.password)) {
            setError('Le mot de passe doit contenir au moins 8 caractères, une majuscule, un chiffre et un caractère spécial');
            return;
        }
        setError('');
        setSuccessMessage('');

        if (formData.password !== formData.re_password) {
            setError('Les mots de passe ne correspondent pas');
            return;
        }

        try {
            const response = await register(formData);

            if (response.status === 201) {
                setSuccessMessage('Un email de confirmation a été envoyé à votre adresse');
                setTimeout(() => navigate('/login'), 3000);
            }
        } catch (error) {
            const errorData = error.response?.data;

            if (errorData) {
                if (errorData.email) {
                    setError(`Email : ${errorData.email.join(', ')}`);
                } else if (errorData.password) {
                    setError(`Mot de passe : ${errorData.password.join(', ')}`);
                } else {
                    setError('Erreur lors de l\'inscription');
                }
            } else {
                setError('Erreur de connexion au serveur');
            }
        }
    };

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900"
        >
            <Card className="w-full max-w-md">
                <CardHeader>
                    <CardTitle className="text-2xl text-center">Créer un compte</CardTitle>
                </CardHeader>
                <form onSubmit={handleSubmit}>
                    <CardContent className="space-y-4">
                        {error && <p className="text-red-500 text-sm">{error}</p>}
                        {successMessage && <p className="text-green-500 text-sm">{successMessage}</p>}

                        <Input
                            type="text"
                            placeholder="Nom d'utilisateur *"
                            value={formData.username}
                            onChange={(e) => setFormData({...formData, username: e.target.value})}
                            required
                        />
                        <Input
                            type="email"
                            placeholder="Email *"
                            value={formData.email}
                            onChange={(e) => setFormData({...formData, email: e.target.value})}
                            required
                        />

                        <Input
                            type="password"
                            placeholder="Mot de passe *"
                            value={formData.password}
                            onChange={(e) => setFormData({...formData, password: e.target.value})}
                            minLength="8"
                            required
                        />

                        <Input
                            type="password"
                            placeholder="Confirmer le mot de passe *"
                            value={formData.re_password}
                            onChange={(e) => setFormData({...formData, re_password: e.target.value})}
                            minLength="8"
                            required
                        />

                        <Input
                            placeholder="Prénom"
                            value={formData.first_name}
                            onChange={(e) => setFormData({...formData, first_name: e.target.value})}
                        />

                        <Input
                            placeholder="Nom"
                            value={formData.last_name}
                            onChange={(e) => setFormData({...formData, last_name: e.target.value})}
                        />
                    </CardContent>

                    <CardFooter className="flex flex-col space-y-3">
                        <Button type="submit" className="w-full">
                            Créer le compte
                        </Button>

                        <div className="text-center text-sm">
                            Déjà un compte ?{' '}
                            <Link to="/login" className="text-primary hover:underline">
                                Se connecter
                            </Link>
                        </div>
                    </CardFooter>
                </form>
            </Card>
        </motion.div>
    );
};

export default Register;