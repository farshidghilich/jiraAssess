# Private Docker Registry Setup Guide

## Your Registry Details

```
Registry URL: nexus.bz91.ir:5443
Type: Nexus (Private Registry)
```

---

## 🔐 Step 1: Configure Docker Registry Authentication

### Option A: Configure Docker Credentials (Recommended)

Create or edit Docker config file:

**Windows:**

```
C:\Users\user1120\.docker\config.json
```

**Mac/Linux:**

```
~/.docker/config.json
```

**Content:**

```json
{
  "auths": {
    "nexus.bz91.ir:5443": {
      "auth": "BASE64_ENCODED_USERNAME_PASSWORD"
    }
  }
}
```

### Getting the Base64 Credentials

**Windows PowerShell:**

```powershell
$username = "your-nexus-username"
$password = "your-nexus-password"
$auth = "$username`:$password"
$base64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($auth))
Write-Output $base64
```

**Mac/Linux Bash:**

```bash
echo -n "your-nexus-username:your-nexus-password" | base64
```

Then paste the result into `config.json`.

### Option B: Use Docker Login Command

```powershell
docker login nexus.bz91.ir:5443
```

When prompted:

- **Username:** your Nexus username
- **Password:** your Nexus password

Docker will automatically save credentials in `config.json`.

---

## 🔍 Step 2: Verify Registry Access

Test if Docker can access your private registry:

```powershell
docker pull nexus.bz91.ir:5443/library/python:3.10-slim
```

Expected output:

```
3.10-slim: Pulling from library/python
...
Status: Downloaded newer image for nexus.bz91.ir:5443/library/python:3.10-slim
```

---

## 🚀 Step 3: Build and Run with Private Registry

### Build Docker Image

```powershell
cd C:\Users\user1120\Desktop\APP\jiraAssess
docker build -t jira-quality-checker:latest .
```

### Run Container

```powershell
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest
```

### Using Docker Compose

```powershell
docker-compose up -d
```

---

## 🔑 Step 4: If Using Authentication in Registry

If your Nexus registry requires authentication for all pulls, ensure the credentials are configured:

**Check credentials are loaded:**

```powershell
cat C:\Users\user1120\.docker\config.json
```

You should see:

```json
{
  "auths": {
    "nexus.bz91.ir:5443": {
      "auth": "..."
    }
  }
}
```

---

## 📝 Files Updated for Private Registry

The following files have been updated to use your private registry:

### ✅ Dockerfile

```dockerfile
FROM nexus.bz91.ir:5443/library/python:3.10-slim
```

### ✅ docker-compose.yml

```yaml
nginx:
  image: nexus.bz91.ir:5443/library/nginx:alpine
```

### ✅ Dockerfile.prod (if exists)

Update similarly if you have this file.

---

## 🛠️ Common Issues & Fixes

### Issue 1: "Failed to resolve source metadata"

```
ERROR: failed to resolve source metadata for nexus.bz91.ir:5443/library/python:3.10-slim
```

**Solution:**

1. Check network connectivity: `ping nexus.bz91.ir`
2. Verify Docker login: `docker login nexus.bz91.ir:5443`
3. Confirm image exists: Check Nexus web UI

### Issue 2: "Unauthorized: Incorrect username or password"

```
ERROR: unauthorized: Incorrect username or password, or user is not an admin
```

**Solution:**

1. Verify credentials: `docker login nexus.bz91.ir:5443`
2. Check config.json is correct: `cat ~/.docker/config.json`
3. Regenerate credentials if needed

### Issue 3: "Certificate validation failed"

```
ERROR: x509: certificate signed by unknown authority
```

**Solution A - Trust Self-Signed Certificate:**

```powershell
docker build --insecure-registry nexus.bz91.ir:5443 -t jira-quality-checker:latest .
```

**Solution B - Configure Docker Daemon:**

**Windows (Docker Desktop):**

1. Right-click Docker icon → Settings
2. Docker Engine
3. Add to JSON:

```json
{
  "insecure-registries": ["nexus.bz91.ir:5443"]
}
```

4. Restart Docker

**Mac/Linux (daemon.json):**

```bash
sudo nano /etc/docker/daemon.json
```

Add:

```json
{
  "insecure-registries": ["nexus.bz91.ir:5443"]
}
```

Then restart Docker daemon.

---

## ✨ Available Base Images in Your Registry

Check what's available in your Nexus registry:

**Python Images:**

- `nexus.bz91.ir:5443/library/python:3.10-slim`
- `nexus.bz91.ir:5443/library/python:3.11-slim`
- `nexus.bz91.ir:5443/library/python:3.10`

**Other Common Images:**

- `nexus.bz91.ir:5443/library/nginx:alpine`
- `nexus.bz91.ir:5443/library/alpine`
- `nexus.bz91.ir:5443/library/ubuntu`

(Check your Nexus web UI for complete list)

---

## 📋 Quick Command Reference

| Task                  | Command                                                                                      |
| --------------------- | -------------------------------------------------------------------------------------------- |
| **Login to Registry** | `docker login nexus.bz91.ir:5443`                                                            |
| **Test Access**       | `docker pull nexus.bz91.ir:5443/library/python:3.10-slim`                                    |
| **Build Image**       | `docker build -t jira-quality-checker:latest .`                                              |
| **Run Container**     | `docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest` |
| **Compose Up**        | `docker-compose up -d`                                                                       |
| **View Logs**         | `docker logs -f jira-checker`                                                                |
| **Check Credentials** | `cat C:\Users\user1120\.docker\config.json`                                                  |

---

## 🚀 Next Steps

1. **Login to Registry:**

   ```powershell
   docker login nexus.bz91.ir:5443
   ```

2. **Verify Access:**

   ```powershell
   docker pull nexus.bz91.ir:5443/library/python:3.10-slim
   ```

3. **Build Docker Image:**

   ```powershell
   .\docker-build.ps1
   # or
   docker build -t jira-quality-checker:latest .
   ```

4. **Run Application:**

   ```powershell
   docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest
   ```

5. **Access Web App:**
   ```
   http://localhost:5000
   ```

---

## 📞 Troubleshooting Checklist

- [ ] Network can reach `nexus.bz91.ir:5443`
- [ ] Docker is logged in to registry
- [ ] Credentials in `~/.docker/config.json`
- [ ] Base image exists in Nexus registry
- [ ] Dockerfile uses correct image path
- [ ] docker-compose.yml uses correct image path
- [ ] Docker build completes without errors
- [ ] Container starts successfully
- [ ] Web app accessible on localhost:5000

---

## ℹ️ Additional Resources

- [Nexus Repository Documentation](https://help.sonatype.com/repomanager3)
- [Docker Registry Authentication](https://docs.docker.com/engine/reference/commandline/login/)
- [Docker Build Context](https://docs.docker.com/build/building/context/)
- [Insecure Registries](https://docs.docker.com/engine/install/linux-postinstall/#insecure-registries)

---

**You're all set! Your Docker configuration now uses your private Nexus registry.** 🚀
