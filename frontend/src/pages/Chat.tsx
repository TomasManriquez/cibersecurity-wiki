import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Button,
  Card,
  CardContent,
  Grid,
  IconButton,
  List,
  ListItem,
  ListItemText,
  Paper,
  TextField,
  Typography,
  Chip,
  Divider,
  CircularProgress,
  Alert,
  Fab,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import {
  Send as SendIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  ThumbUp,
  ThumbDown,
  MenuBook as SourcesIcon,
} from '@mui/icons-material';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { formatDistanceToNow } from 'date-fns';
import { useNavigate, Routes, Route } from 'react-router-dom';
import { apiService } from '../services/api';
import { ChatSession, ChatMessage, ChatQuery } from '../types';
import ReactMarkdown from 'react-markdown';

const Chat: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [currentSession, setCurrentSession] = useState<ChatSession | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [sourcesDialogOpen, setSourcesDialogOpen] = useState(false);
  const [currentSources, setCurrentSources] = useState<any[]>([]);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const { data: chatSessions, isLoading: sessionsLoading } = useQuery({
    queryKey: ['chat-sessions'],
    queryFn: () => apiService.getChatSessions(),
  });

  const sendMessageMutation = useMutation({
    mutationFn: (query: ChatQuery) => apiService.sendMessage(query),
    onSuccess: (response) => {
      // Add assistant message
      const assistantMessage: ChatMessage = {
        id: Date.now(),
        session_id: response.session_id,
        user_id: 0,
        message_type: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
      };
      
      setMessages(prev => [...prev, assistantMessage]);
      setIsTyping(false);
      
      // Refresh sessions to update timestamps
      queryClient.invalidateQueries({ queryKey: ['chat-sessions'] });
    },
  });

  const createSessionMutation = useMutation({
    mutationFn: (title?: string) => apiService.createChatSession(title),
    onSuccess: (session) => {
      setCurrentSession(session);
      setMessages([]);
      queryClient.invalidateQueries({ queryKey: ['chat-sessions'] });
    },
  });

  const feedbackMutation = useMutation({
    mutationFn: ({ messageId, feedback }: { messageId: number; feedback: 'positive' | 'negative' }) =>
      apiService.provideFeedback(messageId, feedback),
  });

  useEffect(() => {
    if (chatSessions) {
      setSessions(chatSessions);
      if (chatSessions.length > 0 && !currentSession) {
        setCurrentSession(chatSessions[0]);
      }
    }
  }, [chatSessions, currentSession]);

  useEffect(() => {
    if (currentSession) {
      setMessages(currentSession.messages || []);
      navigate(`/chat/${currentSession.id}`);
    }
  }, [currentSession, navigate]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || !currentSession) return;

    // Add user message
    const userMessage: ChatMessage = {
      id: Date.now() - 1,
      session_id: currentSession.id,
      user_id: 1,
      message_type: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    const query: ChatQuery = {
      query: inputMessage,
      session_id: currentSession.id,
    };

    sendMessageMutation.mutate(query);
  };

  const handleNewSession = () => {
    const title = prompt('Enter session title (optional):');
    createSessionMutation.mutate(title || undefined);
  };

  const handleSessionSelect = (session: ChatSession) => {
    setCurrentSession(session);
  };

  const handleFeedback = (messageId: number, feedback: 'positive' | 'negative') => {
    feedbackMutation.mutate({ messageId, feedback });
    // Update local state to show feedback
    setMessages(prev => 
      prev.map(msg => 
        msg.id === messageId ? { ...msg, feedback } : msg
      )
    );
  };

  const showSources = (sources: any[]) => {
    setCurrentSources(sources);
    setSourcesDialogOpen(true);
  };

  if (sessionsLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box sx={{ height: 'calc(100vh - 100px)', display: 'flex' }}>
      {/* Sessions Sidebar */}
      <Paper sx={{ width: 300, mr: 2, p: 2, overflowY: 'auto' }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Typography variant="h6">Chat Sessions</Typography>
          <IconButton onClick={handleNewSession} size="small">
            <AddIcon />
          </IconButton>
        </Box>

        <List>
          {sessions.map((session) => (
            <ListItem
              key={session.id}
              button
              selected={currentSession?.id === session.id}
              onClick={() => handleSessionSelect(session)}
              sx={{ mb: 1, borderRadius: 1 }}
            >
              <ListItemText
                primary={session.title || 'Untitled Session'}
                secondary={formatDistanceToNow(new Date(session.updated_at), { addSuffix: true })}
                primaryTypographyProps={{ variant: 'body2' }}
                secondaryTypographyProps={{ variant: 'caption' }}
              />
              <Chip
                size="small"
                label={session.messages?.length || 0}
                sx={{ ml: 1 }}
              />
            </ListItem>
          ))}
        </List>

        {sessions.length === 0 && (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <Typography variant="body2" color="text.secondary">
              No chat sessions yet
            </Typography>
            <Button onClick={handleNewSession} sx={{ mt: 1 }}>
              Start New Chat
            </Button>
          </Box>
        )}
      </Paper>

      {/* Chat Area */}
      <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {currentSession ? (
          <>
            {/* Chat Header */}
            <Paper sx={{ p: 2, mb: 2 }}>
              <Typography variant="h6">
                {currentSession.title || 'Chat Session'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Started {formatDistanceToNow(new Date(currentSession.created_at), { addSuffix: true })}
              </Typography>
            </Paper>

            {/* Messages */}
            <Box sx={{ flex: 1, overflowY: 'auto', mb: 2 }}>
              {messages.map((message, index) => (
                <Box key={index} sx={{ mb: 2 }}>
                  <Box
                    sx={{
                      display: 'flex',
                      justifyContent: message.message_type === 'user' ? 'flex-end' : 'flex-start',
                      mb: 1,
                    }}
                  >
                    <Paper
                      sx={{
                        p: 2,
                        maxWidth: '70%',
                        bgcolor: message.message_type === 'user' ? 'primary.main' : 'background.paper',
                        color: message.message_type === 'user' ? 'primary.contrastText' : 'text.primary',
                      }}
                    >
                      <ReactMarkdown>{message.content}</ReactMarkdown>
                      
                      {message.message_type === 'assistant' && (
                        <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                          <Typography variant="caption" sx={{ mr: 1 }}>
                            {formatDistanceToNow(new Date(message.timestamp), { addSuffix: true })}
                          </Typography>
                          
                          <IconButton
                            size="small"
                            onClick={() => handleFeedback(message.id, 'positive')}
                            color={message.feedback === 'positive' ? 'success' : 'default'}
                          >
                            <ThumbUp fontSize="small" />
                          </IconButton>
                          
                          <IconButton
                            size="small"
                            onClick={() => handleFeedback(message.id, 'negative')}
                            color={message.feedback === 'negative' ? 'error' : 'default'}
                          >
                            <ThumbDown fontSize="small" />
                          </IconButton>
                          
                          {/* Sources button - would show retrieved documents */}
                          <IconButton
                            size="small"
                            onClick={() => showSources([])}
                            title="View sources"
                          >
                            <SourcesIcon fontSize="small" />
                          </IconButton>
                        </Box>
                      )}
                    </Paper>
                  </Box>
                </Box>
              ))}

              {isTyping && (
                <Box sx={{ display: 'flex', justifyContent: 'flex-start', mb: 2 }}>
                  <Paper sx={{ p: 2, maxWidth: '70%' }}>
                    <Typography variant="body2" color="text.secondary">
                      AI is typing...
                    </Typography>
                  </Paper>
                </Box>
              )}

              <div ref={messagesEndRef} />
            </Box>

            {/* Input Area */}
            <Paper sx={{ p: 2 }}>
              <Box sx={{ display: 'flex', gap: 2 }}>
                <TextField
                  fullWidth
                  multiline
                  maxRows={4}
                  placeholder="Type your message..."
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  onKeyPress={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSendMessage();
                    }
                  }}
                  disabled={sendMessageMutation.isPending}
                />
                <Button
                  variant="contained"
                  onClick={handleSendMessage}
                  disabled={!inputMessage.trim() || sendMessageMutation.isPending}
                  sx={{ alignSelf: 'flex-end' }}
                >
                  <SendIcon />
                </Button>
              </Box>
            </Paper>
          </>
        ) : (
          <Box sx={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Box sx={{ textAlign: 'center' }}>
              <Typography variant="h6" gutterBottom>
                No chat session selected
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Select a session from the sidebar or start a new chat
              </Typography>
              <Button
                variant="contained"
                startIcon={<AddIcon />}
                onClick={handleNewSession}
              >
                Start New Chat
              </Button>
            </Box>
          </Box>
        )}
      </Box>

      {/* Sources Dialog */}
      <Dialog open={sourcesDialogOpen} onClose={() => setSourcesDialogOpen(false)}>
        <DialogTitle>Information Sources</DialogTitle>
        <DialogContent>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            The AI assistant used these documents to generate the response:
          </Typography>
          {currentSources.length > 0 ? (
            <List>
              {currentSources.map((source, index) => (
                <ListItem key={index}>
                  <ListItemText
                    primary={source.title}
                    secondary={`Relevance: ${(source.score * 100).toFixed(1)}%`}
                  />
                </ListItem>
              ))}
            </List>
          ) : (
            <Typography variant="body2" color="text.secondary">
              No specific sources were used for this response.
            </Typography>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSourcesDialogOpen(false)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Chat;