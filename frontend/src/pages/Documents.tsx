import React, { useState } from 'react';
import {
  Box,
  Button,
  Card,
  CardContent,
  CardActions,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  IconButton,
  List,
  ListItem,
  ListItemText,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
  CircularProgress,
  MenuItem,
  Select,
  FormControl,
  InputLabel,
  Alert,
  Fab,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Download as DownloadIcon,
  Visibility as ViewIcon,
  Search as SearchIcon,
} from '@mui/icons-material';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { formatDistanceToNow } from 'date-fns';
import { useNavigate, Routes, Route } from 'react-router-dom';
import { apiService } from '../services/api';
import { Document, DocumentCreate, ConfidentialityLevel, isEditor } from '../types';
import { useAuthStore } from '../stores/authStore';
import DocumentEditor from '../components/DocumentEditor';

const Documents: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { user } = useAuthStore();
  
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [selectedConfidentiality, setSelectedConfidentiality] = useState('');
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [documentToDelete, setDocumentToDelete] = useState<Document | null>(null);

  const { data: documents, isLoading } = useQuery({
    queryKey: ['documents', searchTerm, selectedCategory, selectedConfidentiality],
    queryFn: () => apiService.getDocuments(1, 50, searchTerm, selectedCategory, selectedConfidentiality),
  });

  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: () => apiService.getCategories(),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => apiService.deleteDocument(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      setDeleteDialogOpen(false);
      setDocumentToDelete(null);
    },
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

  const handleDelete = (document: Document) => {
    setDocumentToDelete(document);
    setDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (documentToDelete) {
      deleteMutation.mutate(documentToDelete.id);
    }
  };

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          Documents
        </Typography>
        {isEditor(user) && (
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => navigate('/documents/new')}
          >
            New Document
          </Button>
        )}
      </Box>

      {/* Search and Filters */}
      <Paper sx={{ p: 2, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              placeholder="Search documents..."
              variant="outlined"
              size="small"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              InputProps={{
                startAdornment: <SearchIcon sx={{ mr: 1, color: 'action.active' }} />,
              }}
            />
          </Grid>
          <Grid item xs={12} sm={3}>
            <FormControl fullWidth size="small">
              <InputLabel>Category</InputLabel>
              <Select
                value={selectedCategory}
                label="Category"
                onChange={(e) => setSelectedCategory(e.target.value)}
              >
                <MenuItem value="">All Categories</MenuItem>
                {categories?.map((category) => (
                  <MenuItem key={category} value={category}>
                    {category}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={3}>
            <FormControl fullWidth size="small">
              <InputLabel>Confidentiality</InputLabel>
              <Select
                value={selectedConfidentiality}
                label="Confidentiality"
                onChange={(e) => setSelectedConfidentiality(e.target.value)}
              >
                <MenuItem value="">All Levels</MenuItem>
                {Object.values(ConfidentialityLevel).map((level) => (
                  <MenuItem key={level} value={level}>
                    {level}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={2}>
            <Button
              fullWidth
              variant="outlined"
              onClick={() => {
                setSearchTerm('');
                setSelectedCategory('');
                setSelectedConfidentiality('');
              }}
            >
              Clear
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {/* Documents Grid */}
      <Grid container spacing={3}>
        {documents?.items?.map((document) => (
          <Grid item xs={12} sm={6} md={4} key={document.id}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <CardContent sx={{ flexGrow: 1 }}>
                <Typography variant="h6" component="h2" gutterBottom>
                  {document.title}
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  {document.content.substring(0, 150)}...
                </Typography>
                <Box sx={{ mb: 2 }}>
                  <Chip
                    size="small"
                    label={document.confidentiality_level}
                    color={getConfidentialityColor(document.confidentiality_level) as any}
                    sx={{ mr: 1 }}
                  />
                  <Chip
                    size="small"
                    label={document.category}
                    variant="outlined"
                  />
                </Box>
                <Typography variant="body2" color="text.secondary">
                  By {document.author.username}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Updated {formatDistanceToNow(new Date(document.updated_at), { addSuffix: true })}
                </Typography>
                {document.tags.length > 0 && (
                  <Box sx={{ mt: 1 }}>
                    {document.tags.slice(0, 3).map((tag) => (
                      <Chip
                        key={tag}
                        size="small"
                        label={tag}
                        variant="outlined"
                        sx={{ mr: 0.5, mb: 0.5 }}
                      />
                    ))}
                  </Box>
                )}
              </CardContent>
              <CardActions>
                <IconButton
                  size="small"
                  onClick={() => navigate(`/documents/${document.id}`)}
                  title="View"
                >
                  <ViewIcon />
                </IconButton>
                {isEditor(user) && (
                  <IconButton
                    size="small"
                    onClick={() => navigate(`/documents/${document.id}/edit`)}
                    title="Edit"
                  >
                    <EditIcon />
                  </IconButton>
                )}
                <IconButton
                  size="small"
                  onClick={() => apiService.exportDocument(document.id, 'md')}
                  title="Download"
                >
                  <DownloadIcon />
                </IconButton>
                {isEditor(user) && (
                  <IconButton
                    size="small"
                    onClick={() => handleDelete(document)}
                    title="Delete"
                    color="error"
                  >
                    <DeleteIcon />
                  </IconButton>
                )}
              </CardActions>
            </Card>
          </Grid>
        ))}
      </Grid>

      {documents?.items?.length === 0 && (
        <Box sx={{ textAlign: 'center', py: 8 }}>
          <Typography variant="h6" color="text.secondary" gutterBottom>
            No documents found
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Try adjusting your search criteria or create a new document
          </Typography>
        </Box>
      )}

      {/* Delete Confirmation Dialog */}
      <Dialog
        open={deleteDialogOpen}
        onClose={() => setDeleteDialogOpen(false)}
      >
        <DialogTitle>Confirm Delete</DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to delete "{documentToDelete?.title}"? This action cannot be undone.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteDialogOpen(false)}>Cancel</Button>
          <Button
            onClick={confirmDelete}
            color="error"
            disabled={deleteMutation.isPending}
          >
            {deleteMutation.isPending ? <CircularProgress size={24} /> : 'Delete'}
          </Button>
        </DialogActions>
      </Dialog>

      <Routes>
        <Route path="new" element={<DocumentEditor />} />
        <Route path=":id" element={<DocumentEditor />} />
        <Route path=":id/edit" element={<DocumentEditor />} />
      </Routes>
    </Box>
  );
};

export default Documents;