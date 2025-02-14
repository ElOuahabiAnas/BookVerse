import { useState, useEffect } from "react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import axios from "axios";
import { motion } from 'framer-motion';
import { Edit2, Save, X } from 'lucide-react';

const UserSpace = () => {
  const [isEditing, setIsEditing] = useState(false);
  const [user, setUser] = useState(null);
  const [formData, setFormData] = useState(null);
  const [userBooks, setUserBooks] = useState([]);
  const [newBook, setNewBook] = useState({ title: "", author: "", price: "", category: "" });

  // Charger les données utilisateur depuis l'API
  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await axios.get('http://localhost:3000/user');
        setUser(response.data);
        setFormData(response.data);
      } catch (error) {
        console.error('Erreur lors du chargement des données utilisateur :', error);
      }
    };

    fetchUser();
  }, []);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData({ ...formData, [name]: value });
  };

  const handleSave = () => {
    setUser(formData);
    setIsEditing(false);
    console.log("Données utilisateur mises à jour :", formData);
  };

  const handleNewBookChange = (e) => {
    const { name, value } = e.target;
    setNewBook({ ...newBook, [name]: value });
  };

  const handleAddBook = () => {
    if (newBook.title && newBook.author && newBook.price && newBook.category) {
      setUserBooks([...userBooks, { ...newBook, id: Date.now(), cover: "/placeholder.svg" }]);
      setNewBook({ title: "", author: "", price: "", category: "" });
    } else {
      alert("All fields are required to add a book.");
    }
  };

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-lg font-bold text-gray-600">Chargement des données utilisateur...</p>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <Tabs defaultValue="profile" className="w-full">
        <TabsList className="mb-4">
          <TabsTrigger value="profile">Profile</TabsTrigger>
          <TabsTrigger value="myBooks">My Books</TabsTrigger>
          <TabsTrigger value="paypal">PayPal</TabsTrigger>
        </TabsList>
        <TabsContent value="profile">
          <Card>
            <CardHeader>
              <CardTitle className="text-2xl font-bold">Profile</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {isEditing ? (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.3 }}
                >
                  <Input name="name" value={formData.name} onChange={handleInputChange} placeholder="Name" />
                  <Input name="email" value={formData.email} onChange={handleInputChange} placeholder="Email" />
                  <Input name="address" value={formData.address} onChange={handleInputChange} placeholder="Address" />
                  <Input name="phone" value={formData.phone} onChange={handleInputChange} placeholder="Phone" />
                  <div className="flex space-x-2 mt-4">
                    <Button onClick={handleSave}>
                      <Save className="mr-2 h-4 w-4" />
                      Save
                    </Button>
                    <Button variant="outline" onClick={() => setIsEditing(false)}>
                      <X className="mr-2 h-4 w-4" />
                      Cancel
                    </Button>
                  </div>
                </motion.div>
              ) : (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.3 }}
                >
                  <div className="flex items-center space-x-4 mb-4">
                    <Avatar className="h-20 w-20">
                      <AvatarImage src={user.avatar} />
                      <AvatarFallback>{user.name[0]}</AvatarFallback>
                    </Avatar>
                    <div>
                      <h3 className="text-xl font-bold">{user.name}</h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400">{user.email}</p>
                    </div>
                  </div>
                  <p className="mb-2"><strong>Address:</strong> {user.address}</p>
                  <p className="mb-4"><strong>Phone:</strong> {user.phone}</p>
                  <Button onClick={() => setIsEditing(true)}>
                    <Edit2 className="mr-2 h-4 w-4" />
                    Edit Profile
                  </Button>
                </motion.div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="myBooks">
          {/* Add content for My Books tab */}
        </TabsContent>
        <TabsContent value="paypal">
          {/* Add content for PayPal tab */}
        </TabsContent>
      </Tabs>
    </motion.div>
  );
};

export default UserSpace;

