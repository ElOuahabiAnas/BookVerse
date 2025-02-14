import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Heart, ShoppingCart, BookOpen, Check } from 'lucide-react';
import { useAuth } from '../lib/AuthContext';
import { motion, AnimatePresence } from 'framer-motion';
import BookChat from './BookChat';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const BookDetails = ({ book }) => {
  const { user } = useAuth();
  const [showChat, setShowChat] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);

  if (!book) return null;

  const handleStartChat = () => {
    setShowChat(true);
  };

  const handleAddToFavorites = async () => {
    try {
      await axios.post(
          `${API_BASE_URL}/favoris/add/${book.id}/`,
          {},
          {
            headers: {
              'Authorization': `JWT ${localStorage.getItem('access')}`
            }
          }
      );

      // Afficher le message de succès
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
      <div className="space-y-8 relative">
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

        <Card className="overflow-hidden">
          <CardHeader>
            <CardTitle className="text-2xl font-bold text-gray-800 dark:text-white">
              {book.title}
            </CardTitle>
          </CardHeader>
          <CardContent className="grid md:grid-cols-2 gap-6">
            <div>
              <img
                  src={book.cover}
                  alt={book.title}
                  className="w-full h-auto object-cover rounded-lg shadow-md"
              />
            </div>
            <div className="space-y-4">
              <p className="text-gray-700 dark:text-gray-300">
                <strong>Author:</strong> {book.author}
              </p>

              {/* Physical Version */}
              <div className="border rounded-lg p-4 space-y-2">
                <h3 className="font-semibold">Physical Version</h3>
                {book.has_physical_version ? (
                    <>
                      <p className="text-gray-700 dark:text-gray-300">
                        Price: ${book.physical_price.toFixed(2)}
                      </p>
                      <p className="text-gray-700 dark:text-gray-300">
                        Stock: {book.physical_stock}
                      </p>
                      <Button
                          onClick={() => console.log("Buy Physical Copy")}
                          className="w-full"
                          disabled={!book.is_available}
                      >
                        <ShoppingCart className="mr-2 h-4 w-4" />
                        Buy Physical Copy
                      </Button>
                    </>
                ) : (
                    <p className="text-red-500">Physical version not available</p>
                )}
              </div>

              {/* Digital Version */}
              <div className="border rounded-lg p-4 space-y-2">
                <h3 className="font-semibold">Digital Version</h3>
                {book.has_digital_version ? (
                    <>
                      <p className="text-gray-700 dark:text-gray-300">
                        Price: ${book.digital_price.toFixed(2)}
                      </p>
                      <Button
                          onClick={() => console.log("Buy Digital Copy")}
                          className="w-full"
                      >
                        <BookOpen className="mr-2 h-4 w-4" />
                        Buy Digital Copy
                      </Button>
                    </>
                ) : (
                    <p className="text-red-500">Digital version not available</p>
                )}
              </div>

              <div className="space-y-2">
                <Button
                    onClick={handleAddToFavorites}
                    variant="outline"
                    className="w-full"
                >
                  <Heart className="mr-2 h-4 w-4" />
                  Add to Favorites
                </Button>

                <Button
                    onClick={handleStartChat}
                    variant="outline"
                    className="w-full"
                >
                  Chat about this book
                </Button>
              </div>
            </div>
          </CardContent>
          <CardContent>
            <div className="flex gap-2">
              <Badge className="bg-primary/10 text-primary">
                {book.category}
              </Badge>
              <Badge
                  variant={book.is_available ? "success" : "destructive"}
              >
                {book.is_available ? "Available" : "Not Available"}
              </Badge>
            </div>
          </CardContent>
        </Card>

        {showChat && (
            <BookChat
                userId={user?.id}
                bookId={book.id}
                bookTitle={book.title}
            />
        )}
      </div>
  );
};

export default BookDetails;