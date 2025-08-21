# Ultra Minimal Deployment Instructions

What you want: Push code to main -> VM builds Docker image -> runs container.

---
## A. One-time VM Setup (run on VM)
```
sudo apt update && sudo apt install -y docker.io rsync
sudo usermod -aG docker $USER   # log out/in once after this
sudo mkdir -p /opt/youtubeDownloader/{src,downloads}
sudo chown -R $USER:$USER /opt/youtubeDownloader
```
Create deploy script:
```
cat > /opt/youtubeDownloader/deploy.sh <<'EOF'
#!/usr/bin/env bash
set -e
cd /opt/youtubeDownloader/src

echo "Build image"
docker build -t ytcaption:latest .

echo "Stop old container (ignore errors)"
docker rm -f ytcaption 2>/dev/null || true

VIDEO_ARG=""; [ -n "${VIDEO_URL:-}" ] && VIDEO_ARG="${VIDEO_URL}" && echo "VIDEO_URL=${VIDEO_URL}" || echo "No VIDEO_URL"

echo "Run container"
docker run -d --name ytcaption --restart unless-stopped \
  -e VIDEO_URL="${VIDEO_URL:-}" \
  -v /opt/youtubeDownloader/downloads:/downloads \
  ytcaption:latest ${VIDEO_ARG}

echo "Done. Check: docker logs -f ytcaption"
EOF
chmod +x /opt/youtubeDownloader/deploy.sh
```

(If you change the script later, just edit and save.)

---
## B. Azure DevOps Setup (in browser)
1. Make sure self-hosted agent is online in pool SelfHostedPool.
2. Pipeline already exists (file azure-pipelines.yml in repo). If not:
   - Pipelines > New Pipeline > GitHub > select repo > existing YAML > save.
3. (Optional) Add variable VIDEO_URL if you want auto caption run.

---
## C. Automatic Deploy
Just push to main (or master). Pipeline will:
1. Sync code to /opt/youtubeDownloader/src
2. Run /opt/youtubeDownloader/deploy.sh
3. Container rebuilt & restarted.

---
## D. Check Status (on VM)
```
docker ps | grep ytcaption
docker logs -f ytcaption
ls -lh /opt/youtubeDownloader/downloads
```

---
## E. Manual Redeploy (no code change)
```
bash /opt/youtubeDownloader/deploy.sh
```
(Optional pass a video for one run):
```
VIDEO_URL="https://youtu.be/<id>" bash /opt/youtubeDownloader/deploy.sh
```

---
## F. Update VIDEO_URL permanently
In Azure DevOps: Pipeline > Edit > Variables > add/update VIDEO_URL.
Run pipeline again.

---
## G. Troubleshooting
| Problem | Fix |
|---------|-----|
| Permission denied to docker | Log out/in or `newgrp docker` |
| deploy.sh missing | Re-create script from section A |
| No captions output | Video has no English subtitles |
| Variable ignored | Ensure variable name exactly VIDEO_URL |

---
Done.
