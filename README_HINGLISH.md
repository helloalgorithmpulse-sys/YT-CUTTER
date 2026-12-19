# YT CUTTER — Setup (Hinglish)

## Is version mein kya hai?
- YouTube URL ka embedded preview.
- Apni/permission wali video file upload.
- Start aur End time (HH:MM:SS ya MM:SS).
- MP4 export.
- Source resolution, 1080p ya 4K upscale (Lanczos).
- FFmpeg backend.

**Important:** YouTube link preview hota hai; link se direct download/export nahi hota. Export ke liye video file upload karni hogi. YouTube restrictions ko bypass nahi kiya jata. 4K upscale resolution badhata hai, asli lost detail wapas nahi laata.

## Local run (Windows)
1. Python 3.11 install karo.
2. FFmpeg install karo aur PATH mein add karo.
3. Project folder mein PowerShell kholo.
4. Commands:
   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
5. Browser mein `http://127.0.0.1:8000` kholo.

## Online deploy
1. ZIP ko extract karke GitHub repository mein upload karo.
2. Render.com par New → Blueprint ya Web Service choose karo.
3. Repository connect karo. Dockerfile se build hoga.
4. Public URL milne ke baad website online hogi.

## Hosting reality
Video processing CPU/RAM/disk intensive hoti hai. Free hosting plans aksar large uploads, long jobs, disk persistence, ya FFmpeg workloads ke liye suitable nahi hote. Production use ke liye persistent storage aur paid CPU/RAM plan ki zarurat ho sakti hai. Temporary exports server par reh sakte hain; is MVP mein cleanup/expiry automation abhi add nahi hai.
