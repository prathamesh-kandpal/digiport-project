import React from 'react';
import { AppBar, Toolbar, Typography, Button, Box } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { Logout, Dashboard, Add } from '@mui/icons-material';

const Navbar = () => {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem('user') || '{}');

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  return (
    <AppBar position="static">
      <Toolbar>
        <Typography variant="h6" sx={{ flexGrow: 1 }}>
          DigiPort Admin
        </Typography>
        <Typography variant="body2" sx={{ mr: 2 }}>
          Welcome, {user.name}
        </Typography>
        <Button color="inherit" startIcon={<Dashboard />} onClick={() => navigate('/dashboard')}>
          Dashboard
        </Button>
        <Button color="inherit" startIcon={<Add />} onClick={() => navigate('/events/create')}>
          New Event
        </Button>
        <Button color="inherit" startIcon={<Logout />} onClick={handleLogout}>
          Logout
        </Button>
      </Toolbar>
    </AppBar>
  );
};

export default Navbar;
