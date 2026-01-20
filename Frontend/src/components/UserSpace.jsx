import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import axios from "axios";
import { motion } from 'framer-motion';
import {Edit2, LinkIcon, Save, X} from 'lucide-react';

const UserSpace = () => {
  const [isEditing, setIsEditing] = useState(false);
  const [user, setUser] = useState(null);
  const [formData, setFormData] = useState(null);
  const [purchasedBooks, setPurchasedBooks] = useState([]);
  const [isLinkedToPayPal, setIsLinkedToPayPal] = useState(false);
  const [paypalEmail, setPaypalEmail] = useState("");
  const navigate = useNavigate();

   // Charger toutes les données utilisateur au montage du composant
  useEffect(() => {
    const fetchUserData = async () => {
      try {
        const response = await axios.get('http://localhost:8000/utilisateur/user/details/', {
          headers: {
            'Authorization': `JWT ${localStorage.getItem('access')}`
          }
        });

        setUser(response.data);
        setFormData(response.data);
        setIsLinkedToPayPal(response.data.isLinkedToBank); // Vérifie si PayPal est déjà lié
      } catch (error) {
        console.error('Erreur lors du chargement des données utilisateur :', error);
      }
    };

    const fetchPurchasedBooks = async () => {
      try {
        const response = await axios.get('http://localhost:8000/transaction/mes-achats/', {
          headers: {
            'Authorization': `JWT ${localStorage.getItem('access')}`
          }
        });
        setPurchasedBooks(response.data.results);
      } catch (error) {
        console.error("Erreur lors du chargement des livres achetés :", error);
      }
    };

    fetchUserData();
    fetchPurchasedBooks();
  }, []);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData({ ...formData, [name]: value });
  };

  const handleSave = async () => {
    try {
      const response = await axios.post('http://localhost:8000/user/update/', formData, {
        headers: {
          'Authorization': `JWT ${localStorage.getItem('access')}`
        }
      });

      setUser(response.data);
      setIsEditing(false);
    } catch (error) {
      console.error("Erreur lors de la mise à jour du profil :", error);
    }
  };

  const handleLinkPayPal = async () => {
    if (!paypalEmail) {
      alert("Veuillez entrer votre email PayPal.");
      return;
    }

    try {
      const response = await axios.post('http://localhost:8000/utilisateur/user/link-paypal/', {
        email: paypalEmail
      }, {
        headers: {
          'Authorization': `JWT ${localStorage.getItem('access')}`
        }
      });

      if (response.status === 200) {
        setIsLinkedToPayPal(true);
        alert("Votre compte PayPal a été lié avec succès !");
      }
    } catch (error) {
      console.error("Erreur lors de la liaison avec PayPal :", error);
      alert("Échec de la liaison avec PayPal. Veuillez réessayer.");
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

        {/* Onglet Profile */}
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
                  <Input name="first_name" value={formData.first_name} onChange={handleInputChange} placeholder="First Name" />
                  <Input name="last_name" value={formData.last_name} onChange={handleInputChange} placeholder="Last Name" />
                  <Input name="adresse" value={formData.adresse} onChange={handleInputChange} placeholder="Address" />
                  <Input name="telephone" value={formData.telephone} onChange={handleInputChange} placeholder="Phone" />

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
                      <AvatarImage src={user.image} />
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

        {/* Onglet My Books */}
        <TabsContent value="myBooks">
          <h3 className="text-2xl font-bold mb-4 text-gray-800 dark:text-white">My Books</h3>
          {purchasedBooks.length === 0 ? (
            <p className="text-gray-600 dark:text-gray-400">You haven&#39;t purchased any books or articles yet.</p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {purchasedBooks.map((book) => (
                <motion.div
                  key={book.id}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => {
                    if (book.type_livre === "numerique") {
                      navigate(`/readBook/${book.id}`);
                    }
                  }}
                  className="cursor-pointer"
                >
                  <Card className="h-full flex flex-col justify-between overflow-hidden transition-shadow duration-300 ease-in-out hover:shadow-lg">
                    <CardHeader>
                      <img src={book.couverture_path || "/placeholder.jpg"} alt={book.titre} className="w-full h-48 object-cover rounded-t-lg" />
                      <CardTitle className="mt-2 text-lg font-bold text-gray-800 dark:text-white">{book.titre}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-gray-600 dark:text-gray-400">Type: {book.type_livre}</p>
                      <p className="text-lg font-bold text-primary mt-2">Price: ${book.montant}</p>
                      <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Purchased on: {book.date_achat}</p>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </div>
          )}
        </TabsContent>

        {/* Onglet PayPal */}
        <TabsContent value="paypal">
          <Card>
            <CardHeader>
              <CardTitle className="text-2xl font-bold">PayPal Account</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {isLinkedToPayPal ? (
                <p className="text-green-600">Votre compte est déjà lié à PayPal.</p>
              ) : (
                <div className="space-y-3">
                  <Input
                    type="email"
                    placeholder="Entrez votre email PayPal"
                    value={paypalEmail}
                    onChange={(e) => setPaypalEmail(e.target.value)}
                  />
                  <Button onClick={handleLinkPayPal} className="w-full">
                    <LinkIcon className="mr-2 h-5 w-5" />
                    Lier mon compte PayPal
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </motion.div>
  );
};

export default UserSpace;
