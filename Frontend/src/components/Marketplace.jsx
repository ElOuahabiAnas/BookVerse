import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import PropTypes from 'prop-types';
import { Input } from "@/components/ui/input";
import BookCard from "./BookCard";
import { motion } from "framer-motion";

const Marketplace = ({ setSelectedBook }) => {
  const [books, setBooks] = useState([]);
  const [categories, setCategories] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const loadBooks = async () => {
      setLoading(true);
      try {
        console.log('Fetching books...');
        const response = await fetch('http://localhost:8000/livre/');
        console.log('Response:', response);

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        console.log('Raw data:', data);

        // Vérifier si data ou data.results est un tableau
        const booksArray = Array.isArray(data) ? data : data.results;

        if (!booksArray) {
          throw new Error('Invalid data format received from server');
        }

        const formattedBooks = booksArray.map(book => ({
          id: book.id,
          title: book.titre,
          author: book.auteur,
          price: parseFloat(book.prix_physique || 0),
          category: book.categorie,
          cover: book.couverture_path || '/placeholder.jpg',
          is_available: book.est_disponible,
          // Nouveaux champs ajoutés
          physical_price: parseFloat(book.prix_physique || 0),
          digital_price: parseFloat(book.prix_numerique || 0),
          physical_stock: book.stock_physique,
          has_digital_version: book.prix_numerique !== null,
          has_physical_version: book.prix_physique !== null && book.stock_physique > 0
        }));

        console.log('Formatted books:', formattedBooks);
        setBooks(formattedBooks);
        setError(null);
      } catch (error) {
        console.error('Error:', error);
        setError(error.message);
        setBooks([]); // Réinitialiser les livres en cas d'erreur
      } finally {
        setLoading(false);
      }
    };

    loadBooks();
  }, [selectedCategory]);

  const handleItemClick = (book) => {
    setSelectedBook(book);
    navigate(`/book-details/${book.id}`);
  };

  const handleAddToFavorites = (book) => {
    console.log('Adding to favorites:', book);
  };

  const filteredBooks = books.filter((book) =>
      book.title.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
        <div className="flex items-center justify-center min-h-[50vh]">
          <h1>Loading books...</h1>
          <div className="text-lg">Loading status: {loading.toString()}</div>
        </div>
    );
  }

  if (error) {
    return (
        <div className="flex items-center justify-center min-h-[50vh]">
          <h1>Error:</h1>
          <div className="text-lg text-red-500">{error}</div>
        </div>
    );
  }

  return (
      <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
          className="space-y-6"
      >
        <h2 className="text-3xl font-bold text-gray-800 dark:text-white">Marketplace</h2>
        <div className="flex flex-col sm:flex-row space-y-4 sm:space-y-0 sm:space-x-4">
          <Input
              placeholder="Search books..."
              className="max-w-sm"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
          />
          <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="border border-gray-300 dark:border-gray-700 rounded-md p-2 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
          >
            <option value="">All Categories</option>
            {categories.map((category) => (
                <option key={category} value={category}>
                  {category}
                </option>
            ))}
          </select>
        </div>
        <motion.div
            className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"
            variants={{
              hidden: { opacity: 0 },
              show: {
                opacity: 1,
                transition: {
                  staggerChildren: 0.1,
                },
              },
            }}
            initial="hidden"
            animate="show"
        >
          {filteredBooks.map((book) => (
              <motion.div
                  key={book.id}
                  variants={{
                    hidden: { opacity: 0, y: 20 },
                    show: { opacity: 1, y: 0 },
                  }}
              >
                <BookCard
                    book={book}
                    onClick={() => handleItemClick(book)}
                    addToFavorites={handleAddToFavorites}
                />
              </motion.div>
          ))}
        </motion.div>
        {filteredBooks.length === 0 && !loading && (
            <div className="text-center text-gray-500 dark:text-gray-400">
              No books found.
            </div>
        )}
      </motion.div>
  );
};

Marketplace.propTypes = {
  setSelectedBook: PropTypes.func.isRequired,
};

export default Marketplace;