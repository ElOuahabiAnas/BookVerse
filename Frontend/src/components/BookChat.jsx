import React, { useState, useEffect, useRef } from 'react';
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { MessageCircle, Send, Minimize2, Plus, Clock } from 'lucide-react';

// Utilisez VITE_ pour les variables d'environnement avec Vite
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const BookChat = ({ userId, bookId, bookTitle }) => {
    const [messages, setMessages] = useState([]);
    const [chatHistory, setChatHistory] = useState([]);
    const [currentChatId, setCurrentChatId] = useState(null);
    const [newMessage, setNewMessage] = useState('');
    const [loading, setLoading] = useState(false);
    const [isMinimized, setIsMinimized] = useState(false);
    const [showHistory, setShowHistory] = useState(false);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    // Créer un nouveau chat au démarrage s'il n'y en a pas
    useEffect(() => {
        const initializeChat = async () => {
            try {
                const response = await fetch(`${API_BASE_URL}/chatbotAI/${userId}/${bookId}`);
                if (!response.ok) throw new Error('Failed to fetch chat history');
                const data = await response.json();
                setChatHistory(data.chats || []);

                // Si aucun chat n'existe, en créer un nouveau
                if (!data.chats || data.chats.length === 0) {
                    await createNewChat();
                } else {
                    // Utiliser le chat le plus récent
                    setCurrentChatId(data.chats[0].id);
                }
            } catch (error) {
                console.error('Error initializing chat:', error);
            }
        };

        if (userId && bookId) {
            initializeChat();
        }
    }, [userId, bookId]);

    // Fetch messages for current chat
    useEffect(() => {
        const fetchMessages = async () => {
            if (!currentChatId) return;

            try {
                const response = await fetch(`${API_BASE_URL}/chatbotAI/chat_messages/${currentChatId}`);
                if (!response.ok) throw new Error('Failed to fetch messages');
                const data = await response.json();
                setMessages(data.messages || []);
                scrollToBottom();
            } catch (error) {
                console.error('Error fetching messages:', error);
            }
        };

        fetchMessages();
    }, [currentChatId]);

    const createNewChat = async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/chatbotAI/create_chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    utilisateur_id: userId,
                    livre_id: bookId,
                    titre: `Discussion sur ${bookTitle}`
                }),
            });

            if (!response.ok) throw new Error('Failed to create chat');
            const data = await response.json();

            // Refresh chat history
            const historyResponse = await fetch(`${API_BASE_URL}/chatbotAI/${userId}/${bookId}`);
            if (historyResponse.ok) {
                const historyData = await historyResponse.json();
                setChatHistory(historyData.chats || []);
                // Set the most recent chat as current
                if (historyData.chats && historyData.chats.length > 0) {
                    setCurrentChatId(historyData.chats[0].id);
                }
            }
        } catch (error) {
            console.error('Error creating new chat:', error);
        }
    };

    const handleSendMessage = async (e) => {
        e.preventDefault();
        if (!newMessage.trim()) return;

        // Si pas de chat actif, en créer un nouveau
        if (!currentChatId) {
            await createNewChat();
        }

        try {
            setLoading(true);
            const response = await fetch(`${API_BASE_URL}/chatbotAI/groq/${currentChatId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: newMessage
                }),
            });

            if (!response.ok) throw new Error('Failed to send message');

            // Ajouter le message localement pour un feedback immédiat
            setMessages(prev => [...prev, {
                id: Date.now(),
                content: newMessage,
                sender: 'user',
                date_envoye: new Date().toISOString()
            }]);

            // Refresh messages après la réponse
            const messagesResponse = await fetch(`${API_BASE_URL}/chatbotAI/chat_messages/${currentChatId}`);
            if (messagesResponse.ok) {
                const messagesData = await messagesResponse.json();
                setMessages(messagesData.messages || []);
                scrollToBottom();
            }

            setNewMessage('');
        } catch (error) {
            console.error('Error sending message:', error);
        } finally {
            setLoading(false);
        }
    };

    if (isMinimized) {
        return (
            <div className="fixed bottom-4 right-4">
                <Button
                    onClick={() => setIsMinimized(false)}
                    className="rounded-full p-4"
                >
                    <MessageCircle className="h-6 w-6" />
                </Button>
            </div>
        );
    }

    return (
        <Card className="fixed bottom-4 right-4 w-[600px] h-[700px] flex flex-col shadow-lg bg-white dark:bg-gray-800">
            <div className="flex justify-between items-center p-6 border-b">
                <div className="flex gap-2">
                    <h3 className="text-xl font-semibold">Chat sur {bookTitle}</h3>
                    <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => setShowHistory(!showHistory)}
                    >
                        <Clock className="h-5 w-5" />
                    </Button>
                </div>
                <Button
                    variant="ghost"
                    size="icon"
                    onClick={() => setIsMinimized(true)}
                >
                    <Minimize2 className="h-5 w-5" />
                </Button>
            </div>

            {showHistory ? (
                <div className="flex-1 overflow-y-auto p-6">
                    <div className="mb-6">
                        <Button
                            onClick={() => {
                                createNewChat();
                                setShowHistory(false);
                            }}
                            className="w-full flex items-center gap-2 py-3"
                        >
                            <Plus className="h-5 w-5" />
                            Nouvelle conversation
                        </Button>
                    </div>
                    <div className="space-y-3">
                        {chatHistory.map((chat) => (
                            <div
                                key={chat.id}
                                onClick={() => {
                                    setCurrentChatId(chat.id);
                                    setShowHistory(false);
                                }}
                                className="p-4 rounded cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-700"
                            >
                                <div className="font-medium text-lg">{chat.titre}</div>
                                <div className="text-sm text-gray-500">
                                    {new Date(chat.date_debut).toLocaleDateString()}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            ) : (
                <div className="flex-1 overflow-y-auto p-6 space-y-6">
                    {messages.map((message, index) => (
                        <div
                            key={message.id || index}
                            className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                        >
                            <div
                                className={`max-w-[80%] p-4 rounded-lg ${
                                    message.sender === 'user'
                                        ? 'bg-blue-500 text-white'
                                        : 'bg-gray-100 dark:bg-gray-700'
                                }`}
                            >
                                <div className="text-lg">{message.content}</div>
                                <div className="text-xs mt-2 opacity-70">
                                    {new Date(message.date_envoye).toLocaleTimeString()}
                                </div>
                            </div>
                        </div>
                    ))}
                    <div ref={messagesEndRef} />
                </div>
            )}

            <form onSubmit={handleSendMessage} className="p-6 border-t">
                <div className="flex gap-3">
                    <Input
                        value={newMessage}
                        onChange={(e) => setNewMessage(e.target.value)}
                        placeholder="Écrivez votre message..."
                        disabled={loading}
                        className="text-lg py-3"
                    />
                    <Button type="submit" disabled={loading} size="lg">
                        <Send className="h-5 w-5" />
                    </Button>
                </div>
            </form>
        </Card>
    );
};

export default BookChat;