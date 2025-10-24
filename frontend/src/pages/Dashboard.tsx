import React from 'react';
import {
  Box,
  Grid,
  Paper,
  Typography,
  Card,
  CardContent,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  Chip,
  CircularProgress,
} from '@mui/material';
import {
  Description as DocumentsIcon,
  People as UsersIcon,
  Chat as ChatIcon,
  TrendingUp,
} from '@mui/icons-material';
import { useQuery } from '@tanstack/react-query';
import { formatDistanceToNow } from 'date-fns';
import { apiService } from '../services/api';
import { ConfidentialityLevel } from '../types';

const Dashboard: React.FC = () => {
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => apiService.getDashboardStats(),
  });

  const { data: recentDocuments, isLoading: docsLoading } = useQuery({
    queryKey: ['recent-documents'],
    queryFn: () => apiService.getDocuments(1, 5),
  });

  const getConfidentialityColor = (level: ConfidentialityLevel) => {
    switch (level) {
      case ConfidentialityLevel.PUBLIC:
        return 'success';
      case ConfidentialityLevel.INTERNAL:
        return 'info';
      case ConfidentialityLevel.CONFIDENTIAL:
        return 'warning';
      case ConfidentialityLevel.RESTRICTED:
        return 'error';
      default:
        return 'default';
    }
  };

  if (statsLoading || docsLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Dashboard
      </Typography>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <DocumentsIcon color="primary" sx={{ fontSize: 40, mr: 2 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Documents
                  </Typography>
                  <Typography variant="h4" component="div">
                    {stats?.total_documents || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <UsersIcon color="secondary" sx={{ fontSize: 40, mr: 2 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Users
                  </Typography>
                  <Typography variant="h4" component="div">
                    {stats?.total_users || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <ChatIcon color="info" sx={{ fontSize: 40, mr: 2 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Recent Chats
                  </Typography>
                  <Typography variant="h4" component="div">
                    {stats?.recent_chats?.length || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <TrendingUp color="success" sx={{ fontSize: 40, mr: 2 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Growth
                  </Typography>
                  <Typography variant="h4" component="div">
                    +12%
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Recent Documents */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Recent Documents
            </Typography>
            <List>
              {recentDocuments?.items?.slice(0, 5).map((document, index) => (
                <React.Fragment key={document.id}>
                  <ListItem>
                    <ListItemIcon>
                      <DocumentsIcon />
                    </ListItemIcon>
                    <ListItemText
                      primary={document.title}
                      secondary={
                        <Box>
                          <Typography variant="body2" color="text.secondary">
                            By {document.author.username} • {formatDistanceToNow(new Date(document.updated_at), { addSuffix: true })}
                          </Typography>
                          <Box sx={{ mt: 1 }}>
                            <Chip
                              size="small"
                              label={document.confidentiality_level}
                              color={getConfidentialityColor(document.confidentiality_level) as any}
                              sx={{ mr: 1 }}
                            />
                            {document.tags.slice(0, 2).map((tag) => (
                              <Chip
                                key={tag}
                                size="small"
                                label={tag}
                                variant="outlined"
                                sx={{ mr: 0.5 }}
                              />
                            ))}
                          </Box>
                        </Box>
                      }
                    />
                  </ListItem>
                  {index < (recentDocuments?.items?.length || 0) - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </Paper>
        </Grid>

        {/* Quick Actions */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Quick Actions
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              <Button
                variant="contained"
                fullWidth
                onClick={() => window.location.href = '/documents/new'}
              >
                Create New Document
              </Button>
              <Button
                variant="outlined"
                fullWidth
                onClick={() => window.location.href = '/chat'}
              >
                Start Chat Session
              </Button>
              <Button
                variant="outlined"
                fullWidth
                onClick={() => window.location.href = '/documents'}
              >
                Browse Documents
              </Button>
            </Box>
          </Paper>

          {/* System Status */}
          <Paper sx={{ p: 2, mt: 2 }}>
            <Typography variant="h6" gutterBottom>
              System Status
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Typography variant="body2">Database</Typography>
                <Chip size="small" label="Online" color="success" />
              </Box>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Typography variant="body2">AI Service</Typography>
                <Chip size="small" label="Online" color="success" />
              </Box>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Typography variant="body2">Cache</Typography>
                <Chip size="small" label="Online" color="success" />
              </Box>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;