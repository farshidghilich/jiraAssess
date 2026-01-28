# Docker Deployment Guide

This guide explains how to deploy the Jira Quality Checker using Docker and Docker Compose.

## Prerequisites

- Docker installed on your system
- Docker Compose installed
- Jira Personal Access Token

## Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd jiraAssess

# Copy environment template
cp env.docker.template .env

# Edit .env file with your Jira credentials
nano .env
```

### 2. Configure Environment

Edit the `.env` file and set your Jira credentials:

```env
JIRA_URL=https://jira.bz91.ir/
JIRA_PERSONAL_ACCESS_TOKEN=your_actual_token_here
```

### 3. Run with Docker Compose

```bash
# Build and start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down
```

The application will be available at: http://localhost:5000

## Configuration Options

### Basic Deployment

For basic deployment, use the default docker-compose.yml:

```bash
docker-compose up -d
```

### Production Deployment with Nginx

For production with reverse proxy and SSL:

```bash
# Start with nginx reverse proxy
docker-compose --profile production up -d
```

This will start:
- Jira Quality Checker on port 5000 (internal)
- Nginx reverse proxy on ports 80/443

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `JIRA_URL` | Your Jira instance URL | Yes | - |
| `JIRA_PERSONAL_ACCESS_TOKEN` | Jira Personal Access Token | Yes | - |
| `FLASK_ENV` | Flask environment | No | production |
| `FLASK_DEBUG` | Enable Flask debug mode | No | 0 |
| `DEFAULT_LIMIT` | Default issue limit | No | 50 |
| `MAX_CONCURRENT_REQUESTS` | Max concurrent API requests | No | 10 |

### Optional Email Configuration

For email reports (future feature):

```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
EMAIL_FROM=your_email@gmail.com
```

## Docker Commands

### Build and Run

```bash
# Build the image
docker-compose build

# Start services
docker-compose up -d

# Start specific service
docker-compose up -d jira-quality-checker

# View logs
docker-compose logs -f jira-quality-checker

# Restart service
docker-compose restart jira-quality-checker
```

### Maintenance

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Update and restart
docker-compose pull
docker-compose up -d

# Clean up unused images
docker system prune -a
```

### Debugging

```bash
# Access container shell
docker-compose exec jira-quality-checker bash

# View container logs
docker-compose logs jira-quality-checker

# Check container status
docker-compose ps

# View resource usage
docker stats
```

## Data Persistence

The following directories are mounted as volumes:

- `./reports` - Generated CSV/JSON reports
- `./logs` - Application logs (optional)

These directories will persist data even when containers are restarted.

## Health Checks

The application includes health checks:

```bash
# Check application health
curl http://localhost:5000/

# View health status
docker-compose ps
```

## Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Change port in docker-compose.yml
   ports:
     - "5001:5000"  # Use different external port
   ```

2. **Permission issues with volumes**
   ```bash
   # Fix permissions
   sudo chown -R $USER:$USER ./reports ./logs
   ```

3. **Jira connection issues**
   ```bash
   # Check logs
   docker-compose logs jira-quality-checker
   
   # Verify environment variables
   docker-compose exec jira-quality-checker env | grep JIRA
   ```

4. **Memory issues**
   ```bash
   # Add memory limits to docker-compose.yml
   services:
     jira-quality-checker:
       deploy:
         resources:
           limits:
             memory: 512M
   ```

### Performance Tuning

For better performance with large Jira instances:

```yaml
# docker-compose.yml
services:
  jira-quality-checker:
    environment:
      - MAX_CONCURRENT_REQUESTS=20
      - DEFAULT_LIMIT=100
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '2'
```

## Security Considerations

1. **Environment Variables**: Never commit `.env` file with real credentials
2. **Network**: Use Docker networks to isolate services
3. **SSL**: Configure SSL certificates for production
4. **Firewall**: Restrict access to necessary ports only

## Production Deployment

For production deployment:

1. Use environment-specific `.env` files
2. Configure SSL certificates in nginx
3. Set up log rotation
4. Monitor resource usage
5. Implement backup strategy for reports

```bash
# Production deployment
docker-compose --profile production up -d
```

## Backup and Restore

### Backup Reports

```bash
# Create backup
tar -czf reports-backup-$(date +%Y%m%d).tar.gz ./reports

# Restore backup
tar -xzf reports-backup-20231026.tar.gz
```

### Database Backup (if using external DB)

```bash
# Backup (example for PostgreSQL)
docker-compose exec postgres pg_dump -U user dbname > backup.sql

# Restore
docker-compose exec -T postgres psql -U user dbname < backup.sql
```

## Monitoring

### Log Monitoring

```bash
# Follow logs
docker-compose logs -f --tail=100

# Log specific service
docker-compose logs -f jira-quality-checker
```

### Resource Monitoring

```bash
# Monitor resource usage
docker stats

# Monitor specific container
docker stats jira-quality-checker
```

## Scaling

For high-load scenarios:

```yaml
# docker-compose.yml
services:
  jira-quality-checker:
    deploy:
      replicas: 3
    ports:
      - "5000-5002:5000"
```

## Support

If you encounter issues:

1. Check the logs: `docker-compose logs`
2. Verify environment variables
3. Test Jira connectivity
4. Check Docker and Docker Compose versions
5. Review firewall and network settings
