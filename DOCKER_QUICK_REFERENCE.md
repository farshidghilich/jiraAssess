# Docker Quick Reference Card

## 🚀 Quick Start (Copy & Paste)

### Build the Image

```powershell
cd C:\Users\user1120\Desktop\APP\jiraAssess
docker build -t jira-quality-checker:latest .
```

### Run the Container

```powershell
docker run -d `
  --name jira-checker `
  --env-file .env `
  -p 5000:5000 `
  -v "$(Get-Location)/reports:/app/reports" `
  jira-quality-checker:latest
```

### Access the App

```
http://localhost:5000
```

---

## 📋 Common Commands

| Command                             | Purpose                 |
| ----------------------------------- | ----------------------- |
| `docker ps`                         | List running containers |
| `docker ps -a`                      | List all containers     |
| `docker images`                     | List all images         |
| `docker logs jira-checker`          | View container logs     |
| `docker logs -f jira-checker`       | Follow logs (live)      |
| `docker stop jira-checker`          | Stop container          |
| `docker start jira-checker`         | Start container         |
| `docker restart jira-checker`       | Restart container       |
| `docker rm jira-checker`            | Remove container        |
| `docker rmi jira-quality-checker`   | Remove image            |
| `docker stats jira-checker`         | View resource usage     |
| `docker exec -it jira-checker bash` | Enter container         |

---

## 🐳 Docker Compose Commands

| Command                  | Purpose          |
| ------------------------ | ---------------- |
| `docker-compose up -d`   | Start services   |
| `docker-compose down`    | Stop services    |
| `docker-compose logs -f` | View logs        |
| `docker-compose ps`      | List services    |
| `docker-compose restart` | Restart services |

---

## 📁 Important Files

```
Dockerfile              - Standard image definition
Dockerfile.prod         - Production image
docker-compose.yml      - Multi-container setup
.env                    - Configuration (required)
.dockerignore           - Build exclusions
```

---

## ✅ Verification Checklist

Before running:

- [ ] Docker installed: `docker --version`
- [ ] In correct directory: `Get-Location`
- [ ] `.env` file exists: `Test-Path .env`
- [ ] `.env` has credentials: `cat .env`

After running:

- [ ] Container is running: `docker ps`
- [ ] Can access: http://localhost:5000
- [ ] Logs are clean: `docker logs jira-checker`
- [ ] Health check passes: `docker inspect --format='{{.State.Health.Status}}' jira-checker`

---

## 🔧 Troubleshooting Quick Fixes

**Port 5000 in use?**

```powershell
docker run -p 8080:5000 jira-quality-checker:latest
```

**Container won't start?**

```powershell
docker logs jira-checker
```

**Need to rebuild?**

```powershell
docker build -t jira-quality-checker:latest .
```

**Need to restart?**

```powershell
docker restart jira-checker
```

---

## 📊 File Structure

```
C:\Users\user1120\Desktop\APP\jiraAssess\
├── Dockerfile                      ✅ Ready
├── docker-compose.yml              ✅ Ready
├── .env                            ✅ Required
├── requirements.txt                ✅ Ready
├── web_app.py                      ✅ Ready
├── static/                         ✅ Ready
├── templates/                      ✅ Ready
├── reports/                        📁 Auto-created
└── logs/                           📁 Auto-created
```

---

## 🎯 Standard Workflow

```powershell
# 1. Build
docker build -t jira-quality-checker:latest .

# 2. Run
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest

# 3. Check
docker ps

# 4. Access
# Open: http://localhost:5000

# 5. Monitor
docker logs -f jira-checker

# 6. Stop
docker stop jira-checker

# 7. Cleanup
docker rm jira-checker
```

---

## 🔄 Update Workflow

```powershell
# 1. Make code changes
# (Edit your Python files)

# 2. Rebuild
docker build -t jira-quality-checker:latest .

# 3. Stop old container
docker stop jira-checker
docker rm jira-checker

# 4. Run new container
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest

# 5. Verify
docker logs jira-checker
```

---

## 📊 Docker Compose Workflow

```powershell
# 1. Start
docker-compose up -d

# 2. Check
docker-compose ps

# 3. View logs
docker-compose logs -f

# 4. Stop
docker-compose down

# 5. Update code & restart
docker-compose down
docker-compose up -d
```

---

## 🔐 Environment Variables

Your `.env` file must contain:

```env
JIRA_URL=https://jira.bz91.ir
JIRA_USERNAME=your-username
JIRA_PASSWORD=your-password
```

The container automatically loads these at startup.

---

## 💾 Data Persistence

Reports and logs persist on your host machine:

```
./reports/  ←→ /app/reports  (in container)
./logs/     ←→ /app/logs     (in container)
```

---

## 📈 Resource Usage

Monitor in real-time:

```powershell
docker stats jira-checker
```

Set limits:

```powershell
docker run --memory="1g" --cpus="2" jira-quality-checker:latest
```

---

## 🆘 Getting Help

**View detailed logs:**

```powershell
docker logs jira-checker | more
```

**Inspect container:**

```powershell
docker inspect jira-checker
```

**Check health:**

```powershell
docker inspect --format='{{json .State.Health}}' jira-checker | more
```

**Enter container:**

```powershell
docker exec -it jira-checker bash
```

---

## ✨ Key Features

✅ One-command setup
✅ Automatic builds
✅ Volume persistence
✅ Health checks
✅ Logging support
✅ Production ready
✅ Easy updates

---

## 🎉 Quick Summary

1. **Build**: `docker build -t jira-quality-checker:latest .`
2. **Run**: `docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest`
3. **Access**: http://localhost:5000
4. **Monitor**: `docker logs -f jira-checker`
5. **Stop**: `docker stop jira-checker`

Your Jira Quality Checker is now containerized! 🐳
