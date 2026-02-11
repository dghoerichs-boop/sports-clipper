import os
import subprocess
from flask import Flask, render_template_string, request, send_file

app = Flask(__name__)

# HTML INTERFACE
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Cloud Sports Clipper</title>
    <style>
        body { background: #111; color: white; font-family: sans-serif; padding: 20px; text-align: center; }
        input { padding: 10px; width: 60%; border-radius: 5px; border: none; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
        #player { margin: 20px auto; }
        .status { color: #ffff00; margin-top: 10px; white-space: pre-wrap; font-family: monospace; }
        a { color: #00ff00; font-size: 1.2em; text-decoration: none; border: 1px solid #00ff00; padding: 10px; display: inline-block; margin-top: 20px;}
    </style>
    <script src="https://www.youtube.com/iframe_api"></script>
</head>
<body>
    <h2>☁️ Cloud Sports Clipper</h2>
    <div>
        <input type="text" id="url" placeholder="Paste YouTube Link...">
        <button onclick="loadVideo()">Load</button>
    </div>
    <div id="player-box" style="display:none">
        <div id="player"></div>
        <br>
        <button onclick="setStart()" style="background:#f39c12">Set Start ([)</button>
        <button onclick="setEnd()" style="background:#e74c3c">Set End (])</button>
        <p id="times">--:-- to --:--</p>
        <button onclick="download()" style="background:#28a745; width: 50%;">Download Clip</button>
    </div>
    <div id="status" class="status"></div>
    <div id="download-link"></div>

    <script>
        var player, start, end;
        function loadVideo() {
            var url = document.getElementById('url').value;
            var vid = url.match(/(?:v=|youtu\.be\/)([^&?]+)/);
            if (!vid) return alert("Invalid URL");
            document.getElementById('player-box').style.display = 'block';
            if (player) player.loadVideoById(vid[1]);
            else player = new YT.Player('player', { height: '390', width: '640', videoId: vid[1] });
        }
        function setStart() { start = player.getCurrentTime(); update(); }
        function setEnd() { end = player.getCurrentTime(); update(); }
        function update() { document.getElementById('times').innerText = (start?.toFixed(1) || 0) + "s to " + (end?.toFixed(1) || 0) + "s"; }
        
        async function download() {
            var stat = document.getElementById('status');
            stat.innerText = "Processing... Watch the Terminal at the bottom for login codes!";
            var fd = new FormData();
            fd.append('url', document.getElementById('url').value);
            fd.append('start', start);
            fd.append('end', end);
            
            var res = await fetch('/clip', { method: 'POST', body: fd });
            if (res.ok) {
                var blob = await res.blob();
                var url = window.URL.createObjectURL(blob);
                var a = document.createElement('a');
                a.href = url;
                a.download = "clip.mp4";
                a.click();
                stat.innerText = "Done!";
            } else {
                stat.innerText = "Error: " + await res.text();
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home(): return render_template_string(HTML)

@app.route('/clip', methods=['POST'])
def clip():
    url = request.form['url']
    start = request.form['start']
    end = request.form['end']
    filename = "clip.mp4"
    if os.path.exists(filename): os.remove(filename)

    # The Magic Command: --username oauth2 allows interactive login
    cmd = [
        "yt-dlp",
        "--username", "oauth2",
        "--download-sections", f"*{start}-{end}",
        "--force-keyframes-at-cuts",
        "-f", "best[ext=mp4]/best",
        "-o", filename,
        url
    ]
    
    # Run interactive process
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    
    # Stream output to console so you can see the login code
    for line in process.stdout:
        print(line, end='') 

    process.wait()
    
    if process.returncode == 0:
        return send_file(filename, as_attachment=True)
    else:
        return "Failed. Check terminal logs.", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
