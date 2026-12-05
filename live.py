# Live preview of the working copy (..\gymlog) as the test version, for the PC.
# http://127.0.0.1:8791/           -> the app inside a Pixel 9 Pro frame, at the phone's real size in CSS px
# http://127.0.0.1:8791/gymlog-beta/  -> ..\gymlog\index.html in test mode, reloads by itself at every save.
# Usage: python live.py
import http.server, os, socketserver

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'gymlog'))
PAGE = os.path.join(ROOT, 'index.html')
PORT = 8791

# reloads when index.html changes and keeps the scroll position; looks like the Android app (top inset)
INJECT = b"""<style>html { scrollbar-width: none; } html::-webkit-scrollbar { display: none; }</style>
<script>
(function() {
  document.documentElement.classList.add('in-app');
  document.documentElement.style.setProperty('--app-top', (new URLSearchParams(location.search).get('top') || '28') + 'px');
  var y = sessionStorage.getItem('live-y');
  if (y) { sessionStorage.removeItem('live-y'); setTimeout(function() { window.scrollTo(0, +y); }, 400); }
  var seen = null;
  setInterval(function() {
    fetch('/__mtime', { cache: 'no-store' }).then(function(r) { return r.text(); }).then(function(m) {
      if (seen === null) seen = m;
      else if (m !== seen) { sessionStorage.setItem('live-y', String(window.scrollY)); location.reload(); }
    }).catch(function() {});
  }, 700);
})();
</script>
"""

# no service worker in the live preview: always the file on disk
SW = b"self.addEventListener('install', () => self.skipWaiting());\nself.addEventListener('activate', () => self.registration.unregister());\n"

# Pixel 9 Pro as the app shows it: full screen (system bars hidden), rounded corners, punch-hole camera.
# Size in CSS px from the phone (test version -> TEST pill -> Screen); ?w=&h=&top= override it.
FRAME = """<!doctype html><html><head><meta charset="utf-8"><title>Gym log - Pixel 9 Pro</title>
<style>
  html, body { margin: 0; height: 100%; background: #2a2b2e; overflow: hidden; font: 12px system-ui, sans-serif; color: #9a9ba0; }
  #stage { position: absolute; left: 50%; top: 50%; transform-origin: center center; }
  #phone { position: relative; padding: 9px; border-radius: 58px; background: linear-gradient(145deg, #4a4b50, #1c1d20 40%, #3b3c40); box-shadow: 0 30px 80px rgba(0,0,0,.6), inset 0 0 0 1.5px #5c5d62; }
  #screen { position: relative; overflow: hidden; border-radius: 49px; background: #000; }
  #screen iframe { display: block; border: 0; }
  #cam { position: absolute; left: 50%; transform: translateX(-50%); width: 22px; height: 22px; border-radius: 50%; background: radial-gradient(circle at 40% 40%, #2b3a55 0 3px, #07080a 4px); box-shadow: 0 0 0 2px #000; z-index: 5; pointer-events: none; }
  #btn1, #btn2 { position: absolute; right: -3px; width: 3px; border-radius: 0 2px 2px 0; background: #3b3c40; }
  #info { position: absolute; left: 0; right: 0; bottom: -26px; text-align: center; }
</style></head><body>
<div id="stage"><div id="phone"><div id="btn1"></div><div id="btn2"></div>
  <div id="screen"><div id="cam"></div><iframe id="app"></iframe></div>
  <div id="info"></div></div></div>
<script>
  var q = new URLSearchParams(location.search);
  var W = +(q.get('w') || __W__), H = +(q.get('h') || __H__), TOP = +(q.get('top') || __TOP__);
  var f = document.getElementById('app');
  f.style.width = W + 'px'; f.style.height = H + 'px';
  f.src = '/gymlog-beta/?top=' + TOP;
  var cam = document.getElementById('cam');
  // the punch hole sits about 15-37 px from the top edge; Android reserves 68 for the (hidden) status bar
  cam.style.top = '15px';
  document.getElementById('btn1').style.cssText += 'top:' + Math.round(H * .2) + 'px;height:' + Math.round(H * .07) + 'px';
  document.getElementById('btn2').style.cssText += 'top:' + Math.round(H * .31) + 'px;height:' + Math.round(H * .12) + 'px';
  document.getElementById('info').textContent = 'Pixel 9 Pro · ' + W + ' × ' + H + ' · top ' + TOP;
  function fit() {
    // as big as the window allows (the proportions stay the phone's)
    var s = Math.min((innerHeight - 50) / (H + 18), (innerWidth - 20) / (W + 18));
    document.getElementById('stage').style.transform = 'translate(-50%, -50%) translateY(-10px) scale(' + s + ')';
  }
  fit(); addEventListener('resize', fit);
</script></body></html>"""
# measured on Gianluca's phone (5 Dec 2026): 426 x 952 CSS px, 3x, cutout inset 68
DEVICE = {'w': 426, 'h': 952, 'top': 68}


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, ctype):
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/__mtime':
            return self.send(str(os.path.getmtime(PAGE)).encode(), 'text/plain')
        if path in ('/', '/frame'):
            html = FRAME.replace('__W__', str(DEVICE['w'])).replace('__H__', str(DEVICE['h'])).replace('__TOP__', str(DEVICE['top']))
            return self.send(html.encode(), 'text/html; charset=utf-8')
        if not path.startswith('/gymlog-beta/'):
            self.send_response(302)
            self.send_header('Location', '/gymlog-beta/')
            self.end_headers()
            return
        rel = path[len('/gymlog-beta/'):] or 'index.html'
        if rel == 'service-worker.js':
            return self.send(SW, 'application/javascript')
        if rel == 'index.html':
            with open(PAGE, 'rb') as f:
                html = f.read()
            return self.send(html.replace(b'</body>', INJECT + b'</body>', 1), 'text/html; charset=utf-8')
        full = os.path.abspath(os.path.join(ROOT, rel))
        if not full.startswith(ROOT) or not os.path.isfile(full):
            self.send_error(404)
            return
        with open(full, 'rb') as f:
            self.send(f.read(), self.guess_type(full))


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


if __name__ == '__main__':
    print('Live preview: http://127.0.0.1:%d/gymlog-beta/' % PORT)
    S(('127.0.0.1', PORT), H).serve_forever()
