# 🚀 Complete Setup Guide - Bible Assistant Cross-Platform PWA

## Zero-Cost Deployment to Production

---

## 📋 Prerequisites Checklist

### Required
- ✅ Hetzner server with Ubuntu 22.04
- ✅ Server has 8GB+ RAM, 4+ CPU cores
- ✅ SSH access to server
- ✅ Telegram Bot Token (from @BotFather)
- ✅ Domain name (optional but recommended)
- ✅ Git installed locally
- ✅ Node.js 18+ installed locally

### Optional
- ⬜ GitHub account (for auto-deployment)
- ⬜ Android device (for APK testing)
- ⬜ iOS device (for PWA testing)

---

## 🎯 Part 1: Server Setup (Backend)

### Step 1: Backend Deployment

First, deploy the backend services (from previous instructions):

```bash
# SSH into your Hetzner server
ssh root@YOUR_SERVER_IP

# Deploy backend
cd /opt/bible-assistant
./scripts/setup_server.sh
docker-compose up -d
```

**Verify backend is running:**
```bash
curl http://localhost:8000/health
# Should return: {"status": "healthy"}
```

---

## 🌐 Part 2: Frontend PWA Setup

### Step 2: Create React App Locally

On your local machine:

```bash
# Create project directory
mkdir bible-assistant-pwa
cd bible-assistant-pwa

# Initialize React app with PWA template
npx create-react-app . --template cra-template-pwa

# Or use the provided files
# Copy all files from react-app/ directory to current directory
```

### Step 3: Copy Provided Files

```bash
# Copy all provided files
cp -r /path/to/provided/files/* .

# Your structure should look like:
# bible-assistant-pwa/
# ├── public/
# │   ├── manifest.json
# │   ├── service-worker.js
# │   └── icons/
# ├── src/
# │   ├── components/
# │   ├── services/
# │   ├── App.jsx
# │   └── index.js
# ├── scripts/
# │   └── deploy.sh
# └── package.json
```

### Step 4: Configure Environment

Create `.env.production`:

```bash
REACT_APP_API_URL=https://yourdomain.com/api
REACT_APP_VERSION=1.0.0
GENERATE_SOURCEMAP=false
```

### Step 5: Install Dependencies

```bash
npm install
```

### Step 6: Generate App Icons

Create a 512x512px icon (bible-icon.png), then:

```bash
# Install imagemagick
brew install imagemagick  # macOS
sudo apt install imagemagick  # Linux

# Generate all icon sizes
mkdir -p public/icons
convert bible-icon.png -resize 72x72 public/icons/icon-72x72.png
convert bible-icon.png -resize 96x96 public/icons/icon-96x96.png
convert bible-icon.png -resize 128x128 public/icons/icon-128x128.png
convert bible-icon.png -resize 144x144 public/icons/icon-144x144.png
convert bible-icon.png -resize 152x152 public/icons/icon-152x152.png
convert bible-icon.png -resize 192x192 public/icons/icon-192x192.png
convert bible-icon.png -resize 384x384 public/icons/icon-384x384.png
convert bible-icon.png -resize 512x512 public/icons/icon-512x512.png
```

### Step 7: Test Locally

```bash
# Start development server
npm start

# Open browser to http://localhost:3000
# Test all features:
# - Chat interface
# - Voice input
# - Message sending
# - Offline mode (disable network in DevTools)
```

### Step 8: Build for Production

```bash
# Build optimized production bundle
npm run build

# Test production build locally
npx serve -s build -l 3000

# Visit http://localhost:3000
# Test PWA features:
# - Install prompt (Android Chrome)
# - Offline mode
# - Service worker registration
```

---

## 🖥️ Part 3: Server Deployment

### Step 9: Configure Nginx on Server

SSH into server:

```bash
ssh root@YOUR_SERVER_IP
```

Create Nginx configuration:

```bash
sudo nano /etc/nginx/sites-available/bible-assistant
```

Paste this configuration:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL Configuration (will be added by Certbot)
    # ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    # ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Frontend - React PWA
    root /var/www/bible-assistant;
    index index.html;
    
    # PWA Service Worker - no cache
    location = /service-worker.js {
        add_header Cache-Control "no-cache, no-store, must-revalidate";
        add_header Pragma "no-cache";
        add_header Expires "0";
    }
    
    # Static assets - long cache
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Manifest - moderate cache
    location = /manifest.json {
        expires 7d;
        add_header Cache-Control "public";
    }
    
    # API proxy to backend
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # CORS headers (if needed)
        add_header 'Access-Control-Allow-Origin' '$http_origin' always;
        add_header 'Access-Control-Allow-Credentials' 'true' always;
        add_header 'Access-Control-Allow-Methods' 'GET, POST, PUT, DELETE, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'Accept,Authorization,Cache-Control,Content-Type,DNT,If-Modified-Since,Keep-Alive,Origin,User-Agent,X-Requested-With' always;
    }
    
    # SPA routing - serve index.html for all routes
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/bible-assistant /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl reload nginx
```

### Step 10: Set Up SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Test auto-renewal
sudo certbot renew --dry-run

# SSL will auto-renew every 60 days
```

### Step 11: Deploy Frontend to Server

On your local machine:

```bash
# Configure deployment
export DEPLOY_SERVER_HOST=YOUR_SERVER_IP
export DEPLOY_SERVER_USER=root
export REACT_APP_API_URL=https://yourdomain.com/api

# Deploy
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

The script will:
1. Build production bundle
2. Upload to server
3. Extract files
4. Reload Nginx
5. Test deployment

---

## 📱 Part 4: Platform-Specific Setup

### iOS PWA Installation

**For Sister Luvern's iPhone:**

1. Open **Safari** (must be Safari, not Chrome)
2. Go to `https://yourdomain.com`
3. Tap the **Share** button (box with arrow)
4. Scroll down and tap **"Add to Home Screen"**
5. Tap **"Add"** in top right
6. App icon appears on home screen
7. Tap icon to launch app

**Using with Siri:**

1. Open Bible Assistant app
2. Say: **"Hey Siri, send message to Bible Bot"**
3. Siri: "What do you want to say?"
4. Say: **"Play Psalm 23"**
5. App processes and responds

### Android PWA Installation

**Via Chrome:**

1. Open **Chrome** browser
2. Go to `https://yourdomain.com`
3. Tap menu (three dots)
4. Tap **"Install app"** or **"Add to Home Screen"**
5. Tap **"Install"**
6. App icon appears
7. Tap to launch

**Install Prompt (automatic):**
- Chrome will show banner: "Install Bible Assistant?"
- Tap **"Install"**

### Android APK (Optional)

To build native Android APK:

```bash
# Install React Native CLI
npm install -g react-native-cli

# Initialize Android project
npx react-native init BibleAssistantNative
cd BibleAssistantNative

# Copy web code to React Native
# ... (requires React Native conversion)

# Build APK
cd android
./gradlew assembleRelease

# APK located at:
# android/app/build/outputs/apk/release/app-release.apk
```

**For simplicity, PWA is recommended!**

---

## 🧪 Part 5: Testing

### Browser Testing

Test on multiple browsers:

| Browser | Desktop | Mobile |
|---------|---------|--------|
| Chrome | ✅ | ✅ |
| Safari | ✅ | ✅ (iOS) |
| Firefox | ✅ | ✅ |
| Edge | ✅ | ✅ |

### PWA Features Testing

**Test Checklist:**

- [ ] Install prompt appears (Android Chrome)
- [ ] Can install to home screen (iOS Safari)
- [ ] Runs in standalone mode (no browser UI)
- [ ] Icons display correctly
- [ ] Splash screen shows
- [ ] Offline mode works
- [ ] Service worker registers
- [ ] Cache updates properly

**Testing Offline Mode:**

1. Open app
2. Send a few messages
3. Open DevTools → Application → Service Workers
4. Check "Offline" checkbox
5. Try sending message
6. Should queue message
7. Uncheck "Offline"
8. Message should send automatically

### Voice Features Testing

- [ ] Microphone permission requested
- [ ] Voice recognition works
- [ ] Transcription accurate
- [ ] Text-to-speech works
- [ ] Voice responses clear

### Performance Testing

Run Lighthouse audit:

```bash
# In Chrome DevTools
# 1. Open DevTools (F12)
# 2. Go to "Lighthouse" tab
# 3. Select "Progressive Web App"
# 4. Click "Generate report"

# Target scores:
# Performance: 90+
# Accessibility: 90+
# Best Practices: 90+
# SEO: 90+
# PWA: 100
```

---

## 🔧 Part 6: Post-Deployment

### Setup Automated Deployments (GitHub Actions)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy PWA

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install dependencies
        run: npm ci
      
      - name: Build
        run: npm run build
        env:
          REACT_APP_API_URL: ${{ secrets.API_URL }}
      
      - name: Deploy to server
        uses: appleboy/scp-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_KEY }}
          source: "build/*"
          target: "/var/www/bible-assistant"
          rm: true
      
      - name: Restart services
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            sudo systemctl reload nginx
            echo "Deployment complete!"
```

**Add GitHub Secrets:**
1. Go to GitHub repo → Settings → Secrets
2. Add:
   - `SERVER_HOST`: Your server IP
   - `SERVER_USER`: SSH username
   - `SSH_KEY`: Your private SSH key
   - `API_URL`: https://yourdomain.com/api

Now every push to `main` branch auto-deploys! 🎉

### Setup Monitoring

**UptimeRobot (Free):**

1. Go to https://uptimerobot.com
2. Create free account
3. Add monitor:
   - Type: HTTP(s)
   - URL: https://yourdomain.com
   - Interval: 5 minutes
4. Add alert contacts (email/SMS)

**Server Monitoring:**

```bash
# Install htop
sudo apt install htop

# Monitor resources
htop

# Check disk space
df -h

# Check service status
docker-compose ps
systemctl status nginx
```

---

## 👵 Part 7: User Training (Sister Luvern)

### Initial Setup with Her

**Day 1: Installation**
1. Help her install on iPhone (Safari method above)
2. Show her the app icon on home screen
3. Have her tap it to open
4. Send first message: "Hello"

**Day 2: Voice Commands**
1. Show Siri integration:
   - "Hey Siri, send message to Bible Bot"
   - Wait for "What do you want to say?"
   - "Play Psalm 23"
2. Practice with her 3-4 times
3. Let her try solo

**Day 3: Common Requests**
Teach her these phrases:
- "Show me John 3:16"
- "Play Psalm 23"
- "Give me a devotional"
- "Help me pray for [topic]"
- "Find verses about love"

**Day 4-7: Daily Practice**
- Call her daily
- Ask her to show you what she learned
- Answer questions
- Add more phrases

### Create Quick Reference Card

Print this for her:

```
┌─────────────────────────────────────┐
│   BIBLE ASSISTANT - HOW TO USE     │
├─────────────────────────────────────┤
│ 1. TAP blue Bible icon             │
│                                     │
│ 2. SAY to Siri:                    │
│    "Send message to Bible Bot"      │
│                                     │
│ 3. THEN SAY what you want:         │
│    ✓ "Play Psalm 23"               │
│    ✓ "Show me John 3:16"           │
│    ✓ "Give me devotional"          │
│    ✓ "Help me pray"                │
│                                     │
│ 4. OR TAP microphone button        │
│    and speak directly               │
│                                     │
│ HELP: Call George at [PHONE]       │
└─────────────────────────────────────┘
```

---

## 💰 Total Cost Summary

| Item | Setup Cost | Monthly Cost | Annual Cost |
|------|-----------|-------------|-------------|
| Hetzner Server | €0 | €0 | €0 |
| Domain | €10 | €0 | €10 |
| SSL Certificate | €0 | €0 | €0 |
| React/PWA | €0 | €0 | €0 |
| Telegram Bot | €0 | €0 | €0 |
| Development | Your time | €0 | €0 |
| **TOTAL** | **€10** | **€0** | **€10** |

**Ongoing: €0/month forever!** 🎉

---

## 🎯 Success Checklist

**Launch Day:**
- [ ] Backend services running
- [ ] Frontend deployed to server
- [ ] HTTPS working (green padlock)
- [ ] PWA installs on iOS
- [ ] PWA installs on Android
- [ ] Voice commands working
- [ ] Offline mode working
- [ ] Sister Luvern successfully using it

**Week 1:**
- [ ] Daily usage by Sister Luvern
- [ ] No crashes or errors
- [ ] Response times <3 seconds
- [ ] Sister Luvern comfortable with Siri commands

**Month 1:**
- [ ] 99%+ uptime
- [ ] Zero costs incurred
- [ ] Sister Luvern using independently
- [ ] Positive feedback

---

## 🆘 Troubleshooting

Common issues and solutions in DEPLOYMENT_CHECKLIST.md

---

## 🎉 You're Done!

Sister Luvern now has:
- ✅ Website access (desktop/mobile browsers)
- ✅ iOS app (PWA via Safari)
- ✅ Android app (PWA via Chrome)
- ✅ Voice control via Siri
- ✅ Offline capability
- ✅ 24/7 availability
- ✅ **All for €0/month!**

**May God bless this ministry to Sister Luvern! 🙏📖**
