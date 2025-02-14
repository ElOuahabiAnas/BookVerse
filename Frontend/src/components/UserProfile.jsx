import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import { motion } from 'framer-motion';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";

const UserProfile = () => {
  const [user, setUser] = useState(null);
  const [userBooks, setUserBooks] = useState([]);
  const { userId } = useParams();

  useEffect(() => {
    const fetchUserData = async () => {
      try {
        const userResponse = await axios.get(`http://localhost:3000/users/${userId}`);
        setUser(userResponse.data);

        const booksResponse = await axios.get(`http://localhost:3000/books?userId=${userId}`);
        setUserBooks(booksResponse.data);
      } catch (error) {
        console.error('Error fetching user data:', error);
      }
    };

    fetchUserData();
  }, [userId]);

  if (!user) {
    return <div className="text-center mt-8">Loading user profile...</div>;
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="space-y-8"
    >
      <Card>
        <CardHeader>
          <div className="flex items-center space-x-4">
            <Avatar className="h-20 w-20">
              <AvatarImage src={user.avatar} />
              <AvatarFallback>{user.name[0]}</AvatarFallback>
            </Avatar>
            <div>
              <CardTitle className="text-2xl font-bold text-gray-800 dark:text-white">{user.name}</CardTitle>
              <p className="text-gray-600 dark:text-gray-300">{user.email}</p>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <p className="text-gray-700 dark:text-gray-300"><strong>Bio:</strong> {user.bio || 'No bio available.'}</p>
          <p className="text-gray-700 dark:text-gray-300 mt-2"><strong>Joined:</strong> {new Date(user.joinedDate).toLocaleDateString()}</p>
        </CardContent>
      </Card>

      <div>
        <h3 className="text-2xl font-bold mb-4 text-gray-800 dark:text-white">Published Books</h3>
        {userBooks.length === 0 ? (
          <p className="text-gray-600 dark:text-gray-400">This user hasn't published any books yet.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {userBooks.map((book) => (
              <motion.div
                key={book.id}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Link to={`/book-details/${book.id}`}>
                  <Card className="h-full flex flex-col justify-between overflow-hidden transition-shadow duration-300 ease-in-out hover:shadow-lg">
                    <CardHeader>
                      <img src={book.cover} alt={book.title} className="w-full h-48 object-cover rounded-t-lg" />
                      <CardTitle className="mt-2 text-lg font-bold text-gray-800 dark:text-white line-clamp-2">{book.title}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-gray-600 dark:text-gray-400">{book.author}</p>
                      <p className="text-lg font-bold text-primary mt-2">${book.price.toFixed(2)}</p>
                      <Badge className="mt-2 bg-primary/10 text-primary">{book.category}</Badge>
                    </CardContent>
                  </Card>
                </Link>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  );
};

export default UserProfile;

