import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { FaBell } from 'react-icons/fa'; // Importer l'icône FaBell depuis React Icons
import { useContext } from 'react';
import { AppContext } from '../App';
import { Moon, Sun } from 'lucide-react';
import { useAuth } from '../lib/AuthContext';
import {Avatar, AvatarFallback} from "@radix-ui/react-avatar";

const Header = () => {
  const { darkMode, setDarkMode } = useContext(AppContext);
  const { user, logout } = useAuth();

  return (
    <header className="fixed top-0 left-0 right-0 bg-white dark:bg-gray-800 shadow-md z-10">
      <nav className="container mx-auto px-4 py-3 flex justify-between items-center">
        <Link to="/" className="text-2xl font-bold text-primary">BookVerse</Link>
        <div className="flex items-center space-x-4">
          <Link to="/">
            <Button variant="ghost" className="hover:underline">
              Home
            </Button>
          </Link>
          <Link to="/user-space">
            <Button variant="ghost" className="hover:underline">
              My Space
            </Button>
          </Link>
          <Link to="/favorites">
            <Button variant="ghost" className="hover:underline">
              Favorites
            </Button>
          </Link>
          <Link to="/notifications" className="relative">
            <FaBell className="text-white text-2xl hover:text-gray-300 transition-colors" />
            {/* Badge pour le nombre de notifications */}
            <span className="absolute top-0 right-0 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center transform translate-x-2 translate-y-[-2px]">
              3
            </span>
          </Link>
          {user ? (
              <>
                <Button variant="ghost" onClick={logout}>
                  Logout
                </Button>
                <Avatar className="h-8 w-8">
                  <AvatarFallback>{user.email[0]}</AvatarFallback>
                </Avatar>
              </>
          ) : (
              <>
                <Link to="/login">
                  <Button variant="ghost" className="hover:underline">
                    Login
                  </Button>
                </Link>
                <Link to="/register">
                  <Button variant="ghost" className="hover:underline">
                    Register
                  </Button>
                </Link>
              </>
          )}
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setDarkMode(!darkMode)}
            aria-label="Toggle dark mode"
          >
            {darkMode ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </Button>
        </div>
      </nav>
    </header>
  );
};

export default Header;

