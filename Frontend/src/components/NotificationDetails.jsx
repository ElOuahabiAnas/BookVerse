'use client'

import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Bell, Trash2, Eye, X } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

export default function Notifications() {
  const [notifications, setNotifications] = useState([])
  const navigate = useNavigate()

  useEffect(() => {
    fetchNotifications()
  }, [])

  const fetchNotifications = async () => {
    try {
      const response = await axios.get('http://localhost:3000/notifications')
      setNotifications(response.data)
    } catch (error) {
      console.error('Error fetching notifications:', error)
    }
  }

  const markAsRead = async (id) => {
    try {
      await axios.patch(`http://localhost:3000/notifications/${id}`, { read: true })
      setNotifications(notifications.map(notif =>
        notif.id === id ? { ...notif, read: true } : notif
      ))
    } catch (error) {
      console.error('Error marking notification as read:', error)
    }
  }

  const deleteNotification = async (id) => {
    try {
      await axios.delete(`http://localhost:3000/notifications/${id}`)
      setNotifications(notifications.filter(notif => notif.id !== id))
    } catch (error) {
      console.error('Error deleting notification:', error)
    }
  }

  const clearAllNotifications = async () => {
    try {
      await Promise.all(notifications.map(notif =>
        axios.delete(`http://localhost:3000/notifications/${notif.id}`)
      ))
      setNotifications([])
    } catch (error) {
      console.error('Error clearing all notifications:', error)
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="space-y-4 p-4 max-w-2xl mx-auto"
    >
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-3xl font-bold flex items-center text-gray-800 dark:text-white">
          <Bell className="mr-2" />
          Notifications
        </h2>
        <Button onClick={clearAllNotifications} variant="outline" size="sm">
          <Trash2 className="mr-2 h-4 w-4" />
          Clear All
        </Button>
      </div>
      <AnimatePresence>
        {notifications.map((notification) => (
          <motion.div
            key={notification.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.2 }}
          >
            <Card className="mb-4 overflow-hidden">
              <CardContent className="p-0">
                <div className={`p-4 ${notification.read ? 'bg-background' : 'bg-primary/5'}`}>
                  <div className="flex justify-between items-start mb-2">
                    <h3 className="font-semibold text-lg text-gray-800 dark:text-white">{notification.title}</h3>
                    <Badge variant={notification.read ? "secondary" : "default"}>
                      {notification.read ? "Read" : "New"}
                    </Badge>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">{notification.message}</p>
                  <div className="flex justify-end space-x-2">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => deleteNotification(notification.id)}
                    >
                      <X className="h-4 w-4 mr-1" />
                      Delete
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        markAsRead(notification.id)
                        navigate(`/notification-details/${notification.id}`)
                      }}
                    >
                      <Eye className="h-4 w-4 mr-1" />
                      View Details
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </AnimatePresence>
      {notifications.length === 0 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
          className="text-center text-gray-600 dark:text-gray-400 mt-8"
        >
          <Bell className="mx-auto h-12 w-12 mb-4" />
          <p>No notifications at the moment.</p>
        </motion.div>
      )}
    </motion.div>
  )
}

