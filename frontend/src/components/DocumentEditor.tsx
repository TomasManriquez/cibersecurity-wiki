import React, { useState, useEffect } from 'react';
import {
  Box,
  Button,
  Card,
  CardContent,
  Grid,
  TextField,
  Typography,
  Chip,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Paper,
  Alert,
  CircularProgress,
  IconButton,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
} from '@mui/material';
import {
  Save as SaveIcon,
  ArrowBack as BackIcon,
  Upload as UploadIcon,
  Download as DownloadIcon,
} from '@mui/icons-material';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import MDEditor from '@uiw/react-md-editor';
import { apiService } from '../services/api';
import { Document, DocumentCreate, DocumentUpdate, ConfidentialityLevel, isEditor } from '../types';
import { useAuthStore } from '../stores/authStore';

const DocumentEditor: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { user } = useAuthStore();
  
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [category, setCategory] = useState('');
  const [tags, setTags] = useState<string[]>([]);
  const [newTag, setNewTag] = useState('');
  const [confidentialityLevel, setConfidentialityLevel] = useState<ConfidentialityLevel>(ConfidentialityLevel.INTERNAL);
  const [isPublic, setIsPublic] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'saving' | 'saved' | 'error'>('idle');
  const [uploadDialogOpen, setUploadDialogOpen] = useState(false);

  const isEditMode = !!id && id !== 'new';
  const isNewMode = id === 'new';

  const { data: document, isLoading } = useQuery({
    queryKey: ['document', id],
    queryFn: () => apiService.getDocument(Number(id)),
    enabled: isEditMode,
  });

  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: () => apiService.getCategories(),
  });

  const createMutation = useMutation({
    mutationFn: (data: DocumentCreate) => apiService.createDocument(data),
    onSuccess: (newDocument) => {
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      navigate(`/documents/${newDocument.id}`);
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: DocumentUpdate }) => 
      apiService.updateDocument(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      queryClient.invalidateQueries({ queryKey: ['document', id] });
      setSaveStatus('saved');
      setTimeout(() => setSaveStatus('idle'), 2000);
    },
    onError: () => {
      setSaveStatus('error');
    },
  });

  useEffect(() => {
    if (document) {
      setTitle(document.title);
      setContent(document.content);
      setCategory(document.category);
      setTags(document.tags);
      setConfidentialityLevel(document.confidentiality_level);
      setIsPublic(document.is_public);
    }
  }, [document]);

  const handleSave = async () => {
    if (!title.trim() || !content.trim()) {
      return;
    }

    setSaveStatus('saving');

    const documentData = {
      title: title.trim(),
      content,
      category: category.trim() || 'General',
      tags,
      confidentiality_level: confidentialityLevel,
      is_public: isPublic,
    };

    if (isNewMode) {
      createMutation.mutate(documentData);
    } else if (isEditMode) {
      updateMutation.mutate({ id: Number(id), data: documentData });
    }
  };

  const handleAddTag = () => {
    if (newTag.trim() && !tags.includes(newTag.trim())) {
      setTags([...tags, newTag.trim()]);
      setNewTag('');
    }
  };

  const handleRemoveTag = (tagToRemove: string) => {
    setTags(tags.filter(tag => tag !== tagToRemove));
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file && document) {
      try {
        await apiService.uploadAttachment(document.id, file);
        queryClient.invalidateQueries({ queryKey: ['document', id] });
        setUploadDialogOpen(false);
      } catch (error) {
        console.error('Upload failed:', error);
      }
    }
  };

  if (isLoading && isEditMode) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Button
          startIcon={<BackIcon />}
          onClick={() => navigate('/documents')}
        >
          Back to Documents
        </Button>
        
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          {saveStatus === 'saving' && <CircularProgress size={24} />}
          {saveStatus === 'saved' && <Alert severity="success" sx={{ py: 0 }}>Saved!</Alert>}
          {saveStatus === 'error' && <Alert severity="error" sx={{ py: 0 }}>Save failed!</Alert>}
          
          {isEditMode && (
            <Button
              startIcon={<UploadIcon />}
              onClick={() => setUploadDialogOpen(true)}
            >
              Upload File
            </Button>
          )}
          
          {isEditMode && (
            <Button
              startIcon={<DownloadIcon />}
              onClick={() => apiService.exportDocument(Number(id), 'md')}
            >
              Export
            </Button>
          )}
          
          {user && isEditor(user.role) && (
            <Button
              variant="contained"
              startIcon={<SaveIcon />}
              onClick={handleSave}
              disabled={!title.trim() || !content.trim() || saveStatus === 'saving'}
            >
              {isNewMode ? 'Create' : 'Save'}
            </Button>
          )}
        </Box>
      </Box>

      <Grid container spacing={3}>
        {/* Document Editor */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <TextField
                fullWidth
                label="Title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                disabled={!(user && isEditor(user.role))}
                sx={{ mb: 3 }}
              />

              <Typography variant="subtitle1" gutterBottom>
                Content
              </Typography>
              <div data-color-mode="dark">
                <MDEditor
                  value={content}
                  onChange={(value: string | undefined) => setContent(value || '')}
                  height={600}
                  preview="edit"
                  hideToolbar={!(user && isEditor(user.role))}
                  textareaProps={{
                    disabled: !(user && isEditor(user.role)),
                  }}
                />
              </div>
            </CardContent>
          </Card>
        </Grid>

        {/* Document Settings */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, mb: 2 }}>
            <Typography variant="h6" gutterBottom>
              Document Settings
            </Typography>

            <FormControl fullWidth sx={{ mb: 2 }}>
              <InputLabel>Category</InputLabel>
              <Select
                value={category}
                label="Category"
                onChange={(e) => setCategory(e.target.value)}
                disabled={!(user && isEditor(user.role))}
              >
                {categories?.map((cat) => (
                  <MenuItem key={cat} value={cat}>
                    {cat}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <FormControl fullWidth sx={{ mb: 2 }}>
              <InputLabel>Confidentiality Level</InputLabel>
              <Select
                value={confidentialityLevel}
                label="Confidentiality Level"
                onChange={(e) => setConfidentialityLevel(e.target.value as ConfidentialityLevel)}
                disabled={!(user && isEditor(user.role))}
              >
                {Object.values(ConfidentialityLevel).map((level) => (
                  <MenuItem key={level} value={level}>
                    {level}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            {user && isEditor(user.role) && (
              <FormControl fullWidth>
                <InputLabel>Visibility</InputLabel>
                <Select
                  value={isPublic ? 'public' : 'private'}
                  label="Visibility"
                  onChange={(e) => setIsPublic(e.target.value === 'public')}
                >
                  <MenuItem value="private">Private</MenuItem>
                  <MenuItem value="public">Public</MenuItem>
                </Select>
              </FormControl>
            )}
          </Paper>

          {/* Tags */}
          {user && isEditor(user.role) && (
            <Paper sx={{ p: 2, mb: 2 }}>
              <Typography variant="h6" gutterBottom>
                Tags
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, mb: 2, flexWrap: 'wrap' }}>
                {tags.map((tag) => (
                  <Chip
                    key={tag}
                    label={tag}
                    onDelete={() => handleRemoveTag(tag)}
                    size="small"
                  />
                ))}
              </Box>
              <Box sx={{ display: 'flex', gap: 1 }}>
                <TextField
                  size="small"
                  placeholder="Add tag"
                  value={newTag}
                  onChange={(e) => setNewTag(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddTag()}
                />
                <Button onClick={handleAddTag}>Add</Button>
              </Box>
            </Paper>
          )}

          {/* Document Info */}
          {document && (
            <Paper sx={{ p: 2 }}>
              <Typography variant="h6" gutterBottom>
                Document Info
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Created: {new Date(document.created_at).toLocaleString()}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Updated: {new Date(document.updated_at).toLocaleString()}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Version: {document.version}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Author: {document.author.username}
              </Typography>
            </Paper>
          )}

          {/* Attachments */}
          {document?.attachments && document.attachments.length > 0 && (
            <Paper sx={{ p: 2, mt: 2 }}>
              <Typography variant="h6" gutterBottom>
                Attachments ({document.attachments.length})
              </Typography>
              <List>
                {document.attachments.map((attachment) => (
                  <ListItem key={attachment.id}>
                    <ListItemText
                      primary={attachment.filename}
                      secondary={`${(attachment.file_size / 1024).toFixed(1)} KB • ${attachment.mime_type}`}
                    />
                    <ListItemSecondaryAction>
                      <IconButton
                        edge="end"
                        onClick={() => window.open(`/api/v1/documents/${document.id}/attachments/${attachment.id}`, '_blank')}
                      >
                        <DownloadIcon />
                      </IconButton>
                    </ListItemSecondaryAction>
                  </ListItem>
                ))}
              </List>
            </Paper>
          )}
        </Grid>
      </Grid>

      {/* Upload Dialog */}
      <Dialog open={uploadDialogOpen} onClose={() => setUploadDialogOpen(false)}>
        <DialogTitle>Upload Attachment</DialogTitle>
        <DialogContent>
          <input
            type="file"
            onChange={handleFileUpload}
            style={{ marginTop: '16px' }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setUploadDialogOpen(false)}>Cancel</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default DocumentEditor;