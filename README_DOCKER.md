# 🐳 Jira Quality Checker - Docker Deployment

Easy deployment of Jira Quality Checker using Docker and Docker Compose.

## 🚀 Quick Start

### Windows Users

1. **Run the batch script:**
   ```cmd
   docker-run.bat
   ```

2. **Manual setup:**
   ```cmd
   # Copy environment template
   copy env.docker.template .env
   
   # Edit .env with your Jira credentials
   notepad .env
   
   # Start with Docker Compose
   docker-compose up -d
   ```

### Linux/macOS Users

1. **Run the shell script:**
   ```bash
   ./docker-run.sh
   ```

2. **Manual setup:**
   ```bash
   # Copy environment template
   cp env.docker.template .env
   
   # Edit .env with your Jira credentials
   nano .env
   
   # Start with Docker Compose
   docker-compose up -d
   ```

## ⚙️ Configuration

### Required Environment Variables

Edit the `.env` file:

```env
# Your Jira instance
JIRA_URL=https://jira.bz91.ir/

# Your Jira Personal Access Token
JIRA_PERSONAL_ACCESS_TOKEN=your_token_here
```

### Optional Configuration

```env
# Application settings
DEFAULT_LIMIT=50
MAX_CONCURRENT_REQUESTS=10

# Flask settings
FLASK_ENV=production
FLASK_DEBUG=0
```

## 🌐 Access the Application

Once started, access the web interface at:
- **Local:** http://localhost:5000
- **Network:** http://your-server-ip:5000

## 📋 Docker Commands

### Basic Operations

```bash
# Start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down

# Restart
docker-compose restart

# Update and restart
docker-compose pull && docker-compose up -d
```

### Maintenance

```bash
# View running containers
docker-compose ps

# Access container shell
docker-compose exec jira-quality-checker bash

# View resource usage
docker stats

# Clean up unused images
docker system prune -a
```

## 📁 Data Persistence

The following directories are automatically created and mounted:

- `./reports/` - Generated CSV/JSON reports
- `./logs/` - Application logs

These directories persist data between container restarts.

## 🔧 Production Deployment

For production with Nginx reverse proxy:

```bash
# Start with production profile
docker-compose --profile production up -d
```

This includes:
- Nginx reverse proxy on port 80/443
- Rate limiting
- Security headers
- SSL support (configure certificates)

## 🐛 Troubleshooting

### Common Issues

1. **Port 5000 already in use:**
   ```yaml
   # Change port in docker-compose.yml
   ports:
     - "5001:5000"
   ```

2. **Jira connection failed:**
   ```bash
   # Check logs
   docker-compose logs jira-quality-checker
   
   # Verify credentials
   docker-compose exec jira-quality-checker env | grep JIRA
   ```

3. **Permission issues:**
   ```bash
   # Fix directory permissions (Linux/macOS)
   sudo chown -R $USER:$USER ./reports ./logs
   ```

### Health Check

```bash
# Test application health
curl http://localhost:5000/

# Check container health
docker-compose ps
```

## 📊 Monitoring

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f jira-quality-checker

# Last 100 lines
docker-compose logs --tail=100 -f
```

### Resource Monitoring

```bash
# Monitor resource usage
docker stats

# Monitor specific container
docker stats jira-quality-checker
```

## 🔒 Security

### Best Practices

1. **Never commit `.env` file** with real credentials
2. **Use strong Jira tokens** with minimal required permissions
3. **Configure firewall** to restrict access to port 5000
4. **Use SSL in production** with proper certificates
5. **Regular updates** of Docker images

### Network Security

```yaml
# docker-compose.yml - Add network isolation
networks:
  jira-network:
    driver: bridge
    internal: true  # No external access
```

## 🔄 Backup and Restore

### Backup Reports

```bash
# Create backup
tar -czf reports-backup-$(date +%Y%m%d).tar.gz ./reports

# Restore backup
tar -xzf reports-backup-20231026.tar.gz
```

### Container Backup

```bash
# Export container
docker export jira-quality-checker > backup.tar

# Import container
docker import backup.tar jira-quality-checker:backup
```

## 📈 Scaling

For high-load scenarios:

```yaml
# docker-compose.yml
services:
  jira-quality-checker:
    deploy:
      replicas: 3
      resources:
        limits:
          memory: 1G
          cpus: '2'
```

## 🆘 Support

### Getting Help

1. **Check logs:** `docker-compose logs -f`
2. **Verify environment:** Check `.env` file
3. **Test connectivity:** Verify Jira URL and token
4. **Resource check:** `docker stats`
5. **Network check:** `docker network ls`

### Useful Commands

```bash
# Complete cleanup and restart
docker-compose down -v
docker system prune -a
docker-compose up -d --build

# Debug mode
docker-compose -f docker-compose.yml -f docker-compose.debug.yml up -d

# Export logs
docker-compose logs > application.log
```

## 📋 Requirements

- **Docker:** Version 20.10+
- **Docker Compose:** Version 2.0+
- **Memory:** Minimum 512MB RAM
- **Storage:** 1GB free space
- **Network:** Access to Jira instance

## 🎯 Features

✅ **Easy deployment** with one command  
✅ **Data persistence** for reports and logs  
✅ **Health checks** and monitoring  
✅ **Production ready** with Nginx  
✅ **Security** best practices  
✅ **Scalable** architecture  
✅ **Cross-platform** support  

---

**Happy Quality Checking! 🎉**
