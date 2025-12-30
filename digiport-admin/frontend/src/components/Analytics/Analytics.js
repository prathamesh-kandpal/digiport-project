import React, { useState, useEffect } from 'react';
import { Container, Grid, Card, CardContent, Typography } from '@mui/material';
import { Event, People, Schedule, CheckCircle } from '@mui/icons-material';
import { getEvents, getUsers } from '../../services/api';

const Analytics = () => {
  const [stats, setStats] = useState({
    totalEvents: 0,
    upcomingEvents: 0,
    totalUsers: 0,
    completedEvents: 0
  });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const [eventsRes, usersRes] = await Promise.all([
        getEvents(),
        getUsers()
      ]);

      const events = eventsRes.data;
      setStats({
        totalEvents: events.length,
        upcomingEvents: events.filter(e => e.status === 'Scheduled').length,
        completedEvents: events.filter(e => e.status === 'Completed').length,
        totalUsers: usersRes.data.length
      });
    } catch (err) {
      console.error(err);
    }
  };

  const StatCard = ({ icon, title, value, color }) => (
    <Card>
      <CardContent>
        <Grid container spacing={2} alignItems="center">
          <Grid item>
            {React.cloneElement(icon, { sx: { fontSize: 48, color } })}
          </Grid>
          <Grid item xs>
            <Typography variant="h4">{value}</Typography>
            <Typography variant="body2" color="text.secondary">{title}</Typography>
          </Grid>
        </Grid>
      </CardContent>
    </Card>
  );

  return (
    <Container sx={{ mt: 4 }}>
      <Typography variant="h4" gutterBottom>Analytics</Typography>
      <Grid container spacing={3}>
        <Grid item xs={12} md={3}>
          <StatCard
            icon={<Event />}
            title="Total Events"
            value={stats.totalEvents}
            color="primary.main"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            icon={<Schedule />}
            title="Upcoming Events"
            value={stats.upcomingEvents}
            color="warning.main"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            icon={<CheckCircle />}
            title="Completed"
            value={stats.completedEvents}
            color="success.main"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            icon={<People />}
            title="Total Users"
            value={stats.totalUsers}
            color="info.main"
          />
        </Grid>
      </Grid>
    </Container>
  );
};

export default Analytics;
