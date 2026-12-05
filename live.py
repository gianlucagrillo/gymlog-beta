# Live preview of the working copy (..\gymlog) as the test version, for the PC.
# http://127.0.0.1:8791/gymlog-beta/  -> ..\gymlog\index.html in test mode, reloads by itself at every save.
# Usage: python live.py
import http.server, os, socketserver

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'gymlog'))
PAGE = os.path.join(ROOT, 'index.html')
PORT = 8791

# reloads when index.html changes and keeps the scroll position; looks like the Android app (top inset)
INJECT = b"""<script>
(function() {
  document.documentElement.classList.add('in-app');
  document.documentElement.style.setProperty('--app-top', '28px');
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
