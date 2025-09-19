import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { io, Socket } from 'socket.io-client';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-hot-toast';

interface ChatMessage {
  id: string;
  roomId: string;
  senderId: number;
  senderName: string;
  content: string;
  messageType: 'text' | 'image' | 'file' | 'system' | 'order' | 'product';
  attachment?: string;
  relatedOrder?: number;
  relatedProduct?: number;
  reactions: Record<string, string[]>;
  isEdited: boolean;
  isDeleted: boolean;
  createdAt: string;
}

interface ChatRoom {
  id: string;
  name: string;
  type: 'support' | 'seller' | 'admin' | 'general';
  description: string;
  participants: number[];
  moderators: number[];
  isActive: boolean;
  isPublic: boolean;
  maxParticipants?: number;
  createdAt: string;
}

interface ChatParticipant {
  userId: number;
  roomId: string;
  isOnline: boolean;
  lastSeen: string;
  isMuted: boolean;
  notificationsEnabled: boolean;
  isModerator: boolean;
  isAdmin: boolean;
}

interface ChatContextType {
  // État de la connexion
  isConnected: boolean;
  socket: Socket | null;
  
  // Salles de chat
  rooms: ChatRoom[];
  currentRoom: ChatRoom | null;
  
  // Messages
  messages: ChatMessage[];
  unreadCount: number;
  
  // Participants
  participants: ChatParticipant[];
  onlineUsers: number[];
  
  // Actions
  joinRoom: (roomId: string) => void;
  leaveRoom: (roomId: string) => void;
  sendMessage: (content: string, messageType?: string, attachment?: File) => void;
  sendReaction: (messageId: string, reaction: string) => void;
  editMessage: (messageId: string, newContent: string) => void;
  deleteMessage: (messageId: string) => void;
  markAsRead: (roomId: string) => void;
  
  // Gestion des salles
  createRoom: (name: string, type: string, isPublic?: boolean) => void;
  inviteUser: (roomId: string, userId: number) => void;
  muteUser: (roomId: string, userId: number) => void;
  unmuteUser: (roomId: string, userId: number) => void;
}

const ChatContext = createContext<ChatContextType | undefined>(undefined);

export const useChat = (): ChatContextType => {
  const context = useContext(ChatContext);
  if (!context) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
};

interface ChatProviderProps {
  children: ReactNode;
}

export const ChatProvider: React.FC<ChatProviderProps> = ({ children }) => {
  const { isAuthenticated, user } = useAuth();
  const [socket, setSocket] = useState<Socket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [rooms, setRooms] = useState<ChatRoom[]>([]);
  const [currentRoom, setCurrentRoom] = useState<ChatRoom | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [participants, setParticipants] = useState<ChatParticipant[]>([]);
  const [onlineUsers, setOnlineUsers] = useState<number[]>([]);

  // Initialiser la connexion Socket.IO
  useEffect(() => {
    if (isAuthenticated && user) {
      const newSocket = io(process.env.REACT_APP_SOCKET_URL || 'http://localhost:8000', {
        auth: {
          token: localStorage.getItem('access_token'),
          userId: user.id,
        },
        transports: ['websocket', 'polling'],
      });

      newSocket.on('connect', () => {
        console.log('Connecté au chat');
        setIsConnected(true);
        toast.success('Connecté au chat en direct');
      });

      newSocket.on('disconnect', () => {
        console.log('Déconnecté du chat');
        setIsConnected(false);
        toast.error('Déconnecté du chat');
      });

      newSocket.on('error', (error) => {
        console.error('Erreur chat:', error);
        toast.error('Erreur de connexion au chat');
      });

      // Événements de chat
      newSocket.on('message', (message: ChatMessage) => {
        setMessages(prev => [...prev, message]);
        
        // Notification si ce n'est pas notre message
        if (message.senderId !== user.id) {
          toast.success(`Nouveau message de ${message.senderName}`);
        }
      });

      newSocket.on('message_edited', (message: ChatMessage) => {
        setMessages(prev => 
          prev.map(msg => msg.id === message.id ? message : msg)
        );
      });

      newSocket.on('message_deleted', (messageId: string) => {
        setMessages(prev => 
          prev.map(msg => 
            msg.id === messageId ? { ...msg, isDeleted: true } : msg
          )
        );
      });

      newSocket.on('reaction_added', (data: { messageId: string; reaction: string; userId: number }) => {
        setMessages(prev => 
          prev.map(msg => {
            if (msg.id === data.messageId) {
              const newReactions = { ...msg.reactions };
              if (!newReactions[data.reaction]) {
                newReactions[data.reaction] = [];
              }
              if (!newReactions[data.reaction].includes(data.userId.toString())) {
                newReactions[data.reaction].push(data.userId.toString());
              }
              return { ...msg, reactions: newReactions };
            }
            return msg;
          })
        );
      });

      newSocket.on('user_joined', (data: { roomId: string; user: any }) => {
        setOnlineUsers(prev => [...prev, data.user.id]);
        toast(`${data.user.username} a rejoint le chat`, { icon: 'ℹ️' });
      });

      newSocket.on('user_left', (data: { roomId: string; user: any }) => {
        setOnlineUsers(prev => prev.filter(id => id !== data.user.id));
        toast(`${data.user.username} a quitté le chat`, { icon: 'ℹ️' });
      });

      newSocket.on('rooms_updated', (updatedRooms: ChatRoom[]) => {
        setRooms(updatedRooms);
      });

      newSocket.on('unread_count', (count: number) => {
        setUnreadCount(count);
      });

      setSocket(newSocket);

      return () => {
        newSocket.close();
      };
    }
  }, [isAuthenticated, user]);

  // Actions du chat
  const joinRoom = (roomId: string) => {
    if (socket) {
      socket.emit('join_room', { roomId });
      const room = rooms.find(r => r.id === roomId);
      if (room) {
        setCurrentRoom(room);
      }
    }
  };

  const leaveRoom = (roomId: string) => {
    if (socket) {
      socket.emit('leave_room', { roomId });
      if (currentRoom?.id === roomId) {
        setCurrentRoom(null);
        setMessages([]);
      }
    }
  };

  const sendMessage = (content: string, messageType: string = 'text', attachment?: File) => {
    if (socket && currentRoom) {
      const messageData = {
        roomId: currentRoom.id,
        content,
        messageType,
        attachment: attachment ? attachment.name : undefined,
      };
      
      socket.emit('send_message', messageData);
    }
  };

  const sendReaction = (messageId: string, reaction: string) => {
    if (socket) {
      socket.emit('add_reaction', { messageId, reaction });
    }
  };

  const editMessage = (messageId: string, newContent: string) => {
    if (socket) {
      socket.emit('edit_message', { messageId, newContent });
    }
  };

  const deleteMessage = (messageId: string) => {
    if (socket) {
      socket.emit('delete_message', { messageId });
    }
  };

  const markAsRead = (roomId: string) => {
    if (socket) {
      socket.emit('mark_read', { roomId });
    }
  };

  const createRoom = (name: string, type: string, isPublic: boolean = false) => {
    if (socket) {
      socket.emit('create_room', { name, type, isPublic });
    }
  };

  const inviteUser = (roomId: string, userId: number) => {
    if (socket) {
      socket.emit('invite_user', { roomId, userId });
    }
  };

  const muteUser = (roomId: string, userId: number) => {
    if (socket) {
      socket.emit('mute_user', { roomId, userId });
    }
  };

  const unmuteUser = (roomId: string, userId: number) => {
    if (socket) {
      socket.emit('unmute_user', { roomId, userId });
    }
  };

  const value: ChatContextType = {
    isConnected,
    socket,
    rooms,
    currentRoom,
    messages,
    unreadCount,
    participants,
    onlineUsers,
    joinRoom,
    leaveRoom,
    sendMessage,
    sendReaction,
    editMessage,
    deleteMessage,
    markAsRead,
    createRoom,
    inviteUser,
    muteUser,
    unmuteUser,
  };

  return (
    <ChatContext.Provider value={value}>
      {children}
    </ChatContext.Provider>
  );
};

export default ChatProvider;
