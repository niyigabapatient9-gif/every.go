# VPS Deployment Guide for `every.go` Backend

Follow these steps to deploy your NestJS backend and MySQL database on a Linux VPS (e.g. Ubuntu 22.04 / DigitalOcean / AWS EC2).

---

## Prerequisites on your VPS
1. **Node.js** (v18 or v20+) & Yarn/npm
2. **Docker & Docker Compose** (for MySQL)
3. **PM2** (Process manager for Node.js)
4. **Nginx** (Reverse proxy)

---

## Step 1: Clone Repository & Setup Environment
1. SSH into your VPS and clone your repository:
   ```bash
   git clone <your-repository-url> every.go
   cd every.go/backend
   ```
2. Create your production `.env` file (`backend/.env`):
   ```bash
   nano .env
   ```
   Paste your production configuration:
   ```env
   PORT=9400
   JWT_SECRET=your_very_secure_production_jwt_secret_key
   THROTTLE_TTL=60
   THROTTLE_LIMIT=30
   NODE_ENV=production

   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_secure_mysql_password
   DB_NAME=every_go_db
   ```

---

## Step 2: Start MySQL in Docker
Run the official MySQL 8.0 container on your VPS:
```bash
docker run --name every-mysql \
  -e MYSQL_ROOT_PASSWORD=your_secure_mysql_password \
  -e MYSQL_DATABASE=every_go_db \
  -p 3306:3306 \
  -d mysql:8.0
```

---

## Step 3: Install Dependencies and Build
```bash
yarn install
yarn build
```

---

## Step 4: Run with PM2 (Process Manager)
1. Install PM2 globally (if not already installed):
   ```bash
   sudo npm install -g pm2
   ```
2. Start the application with PM2:
   ```bash
   pm2 start dist/main.js --name "every-backend"
   ```
3. Configure PM2 to start on system boot:
   ```bash
   pm2 startup
   pm2 save
   ```

---

## Step 5: Configure Nginx Reverse Proxy
1. Create an Nginx configuration file:
   ```bash
   sudo nano /etc/nginx/sites-available/every-backend
   ```
2. Add the following configuration (replace `api.yourdomain.com` with your domain):
   ```nginx
   server {
       listen 80;
       server_name api.yourdomain.com;

       location / {
           proxy_pass http://localhost:9400;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }
   }
   ```
3. Enable the site and test Nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/every-backend /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

---

## Step 6: Enable SSL (HTTPS) with Certbot
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d api.yourdomain.com
```
