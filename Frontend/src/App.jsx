import { createContext, useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom';
import { useAuth } from './lib/AuthContext';
import Header from './components/Header';
import Marketplace from './components/Marketplace';
import UserSpace from './components/UserSpace';
import Favorites from './components/Favorites';
import BookDetails from './components/BookDetails';
import Notifications from "./components/Notifications";
import NotificationDetails from "./components/NotificationDetails";
import UserProfile from './components/UserProfile';
import Sidebar from "@/components/Sidebar.jsx";
import Login from './components/Login';
import Register from './components/Register';
import EmailVerification from "@/components/EmailVerification.jsx";

export const AppContext = createContext();

const PrivateRoute = ({ children }) => {
    const { user } = useAuth();
    const navigate = useNavigate();

    useEffect(() => {
        if (!user) navigate('/login');
    }, [user, navigate]);

    return user ? children : null;
};

function App() {
    const [selectedBook, setSelectedBook] = useState(null);
    const [favorites, setFavorites] = useState([]);
    const [darkMode, setDarkMode] = useState(false);

    useEffect(() => {
        if (darkMode) {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
    }, [darkMode]);

    const addToFavorites = (book) => {
        if (!favorites.find((fav) => fav.id === book.id)) {
            setFavorites([...favorites, book]);
        }
    };

    const removeFromFavorites = (bookId) => {
        setFavorites(favorites.filter((book) => book.id !== bookId));
    };

    const borrowBook = (book) => {
        console.log(`Borrowing book: ${book.title}`);
    };

    return (
        <AppContext.Provider value={{
            darkMode,
            setDarkMode,
            favorites,
            setFavorites,
            addToFavorites,
            removeFromFavorites,
            borrowBook
        }}>
            <Router>
                <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
                    <Header />
                    <main className="container mx-auto px-4 py-8 mt-16 space-y-8">
                        <Routes>
                            {/* Public Routes */}
                            <Route path="/login" element={<Login />} />
                            <Route path="/register" element={<Register />} />
                            <Route path="/activate/:uid/:token" element={<EmailVerification />} />

                            {/* Protected Routes */}
                            <Route path="/" element={
                                <PrivateRoute>
                                    <Marketplace setSelectedBook={setSelectedBook} />
                                </PrivateRoute>
                            } />
                            <Route path="/user-space" element={
                                <PrivateRoute>
                                    <UserSpace />
                                </PrivateRoute>
                            } />
                            <Route path="/favorites" element={
                                <PrivateRoute>
                                    <Favorites
                                        favorites={favorites}
                                        removeFromFavorites={removeFromFavorites}
                                    />
                                </PrivateRoute>
                            } />
                            <Route path="/book-details/:id" element={
                                <PrivateRoute>
                                    <BookDetails
                                        book={selectedBook}
                                        addToFavorites={addToFavorites}
                                        borrowBook={borrowBook}
                                    />
                                </PrivateRoute>
                            } />
                            <Route path="/notifications" element={
                                <PrivateRoute>
                                    <Notifications />
                                </PrivateRoute>
                            } />
                            <Route path="/notification-details/:id" element={
                                <PrivateRoute>
                                    <NotificationDetails />
                                </PrivateRoute>
                            } />
                            <Route path="/user/:userId" element={
                                <PrivateRoute>
                                    <UserProfile />
                                </PrivateRoute>
                            } />
                            <Route path="/sidebar" element={
                                <PrivateRoute>
                                    <Sidebar />
                                </PrivateRoute>
                            } />
                        </Routes>
                    </main>
                    <footer className="bg-white dark:bg-gray-800 shadow-inner py-4 mt-8">
                        <div className="container mx-auto text-center text-gray-600 dark:text-gray-400">
                            © 2025 BookVerse. All rights reserved.
                        </div>
                    </footer>
                </div>
            </Router>
        </AppContext.Provider>
    );
}

export default App;