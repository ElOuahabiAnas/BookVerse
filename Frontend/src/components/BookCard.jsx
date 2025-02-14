import PropTypes from 'prop-types';
import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../lib/AuthContext';
import axios from 'axios';
import { Check } from 'lucide-react';

const BookCard = ({ book, onClick }) => {
  const [showSuccess, setShowSuccess] = useState(false);
  const { user } = useAuth();

  if (!book) return null;

  const handleAddToFavorites = async (e) => {
    e.stopPropagation();
    try {
      const response = await axios.post(
          `http://localhost:8000/favoris/add/${book.id}/`,
          {},
          {
            headers: {
              'Authorization': `JWT ${localStorage.getItem('access')}`
            }
          }
      );
      setShowSuccess(true);
      // Cacher le message après 3 secondes
      setTimeout(() => {
        setShowSuccess(false);
      }, 3000);
    } catch (error) {
      console.error("Erreur lors de l'ajout aux favoris :", error);
    }
  };

  return (
      <motion.div
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="relative"
      >
        <AnimatePresence>
          {showSuccess && (
              <motion.div
                  initial={{ opacity: 0, y: -20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className="absolute top-0 left-0 right-0 z-50 p-3"
              >
                <div className="flex items-center gap-2 rounded-lg bg-green-100 p-3 text-sm text-green-600 dark:bg-green-900/50 dark:text-green-400">
                  <Check className="h-4 w-4" />
                  <span>Book added to favorites successfully!</span>
                </div>
              </motion.div>
          )}
        </AnimatePresence>

        <Card className="h-full flex flex-col justify-between overflow-hidden transition-shadow duration-300 ease-in-out hover:shadow-lg">
          <CardHeader className="cursor-pointer" onClick={onClick}>
            <img
                src={book.cover || "/placeholder.png"}
                alt={book.title}
                className="w-full h-48 object-cover rounded-t-lg"
                onError={(e) => {
                  e.target.src = "/placeholder.png";
                }}
            />
            <CardTitle className="mt-2 text-lg font-bold text-gray-800 dark:text-white line-clamp-2">
              {book.title}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-600 dark:text-gray-400">{book.author}</p>
            <div className="space-y-1">
              {book.price && (
                  <p className="text-lg font-bold text-primary">
                    Physical: ${book.price.toFixed(2)}
                  </p>
              )}
              {book.digital_price && (
                  <p className="text-lg font-bold text-primary">
                    Digital: ${book.digital_price.toFixed(2)}
                  </p>
              )}
            </div>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
              Category: {book.category}
            </p>
          </CardContent>
          <CardFooter>
            <Button
                onClick={handleAddToFavorites}
                className="w-full mt-2"
                variant="outline"
            >
              Add to Favorites
            </Button>
          </CardFooter>
        </Card>
      </motion.div>
  );
};

BookCard.propTypes = {
  book: PropTypes.shape({
    id: PropTypes.number.isRequired,
    title: PropTypes.string.isRequired,
    author: PropTypes.string,
    price: PropTypes.number,
    digital_price: PropTypes.number,
    category: PropTypes.string,
    cover: PropTypes.string,
    is_available: PropTypes.bool,
  }).isRequired,
  onClick: PropTypes.func.isRequired,
};

export default BookCard;