import { useEffect, useState } from "react";
import axios from "axios";
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "./ui/card";
import { Button } from "@/components/ui/button";
import { motion } from 'framer-motion';
import { Trash2 } from 'lucide-react';
import { useAuth } from '../lib/AuthContext';

const Favorites = () => {
  const [favorites, setFavorites] = useState([]);
  const { user } = useAuth();

  // Charger les favoris depuis le backend Django
  useEffect(() => {
    const fetchFavorites = async () => {
      try {
        const response = await axios.get('http://localhost:8000/favoris/', {
          headers: {
            'Authorization': `JWT ${localStorage.getItem('access')}`
          }
        });
        setFavorites(response.data.results);
      } catch (error) {
        console.error("Erreur lors du chargement des favoris :", error);
      }
    };

    if (user) {
      fetchFavorites();
    }
  }, [user]);

  const handleRemoveFromFavorites = async (bookId) => {
    try {
      await axios.delete(`http://localhost:8000/favoris/remove/${bookId}/`, {
        headers: {
          'Authorization': `JWT ${localStorage.getItem('access')}`
        }
      });
      // Mettre à jour l'état local après la suppression
      setFavorites(favorites.filter(book => book.id !== bookId));
    } catch (error) {
      console.error("Erreur lors de la suppression du favori :", error);
    }
  };

  return (
      <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
          className="space-y-6"
      >
        <h2 className="text-3xl font-bold text-gray-800 dark:text-white">Favorites</h2>
        {favorites.length === 0 ? (
            <p className="text-gray-600 dark:text-gray-400">You haven't added any books to your favorites yet.</p>
        ) : (
            <motion.div
                className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"
                variants={{
                  hidden: { opacity: 0 },
                  show: {
                    opacity: 1,
                    transition: {
                      staggerChildren: 0.1
                    }
                  }
                }}
                initial="hidden"
                animate="show"
            >
              {favorites.map((book) => (
                  <motion.div
                      key={book.id}
                      variants={{
                        hidden: { opacity: 0, y: 20 },
                        show: { opacity: 1, y: 0 }
                      }}
                  >
                    <Card className="h-full flex flex-col justify-between overflow-hidden transition-shadow duration-300 ease-in-out hover:shadow-lg">
                      <CardHeader>
                        <img
                            src={book.couverture_path || '/placeholder-book.jpg'}
                            alt={book.titre}
                            className="w-full h-48 object-cover rounded-t-lg"
                        />
                        <CardTitle className="mt-2 text-lg font-bold text-gray-800 dark:text-white">
                          {book.titre}
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <p className="text-sm text-gray-600 dark:text-gray-400">{book.auteur}</p>
                      </CardContent>
                      <CardFooter>
                        <Button
                            variant="outline"
                            onClick={() => handleRemoveFromFavorites(book.id)}
                            className="w-full"
                        >
                          <Trash2 className="mr-2 h-4 w-4" />
                          Remove from Favorites
                        </Button>
                      </CardFooter>
                    </Card>
                  </motion.div>
              ))}
            </motion.div>
        )}
      </motion.div>
  );
};

export default Favorites;