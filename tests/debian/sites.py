"""Stand-ins for streaming sites, so tests never touch the real ones."""
import http.server
import time
import urllib.parse

PAGE = """<!DOCTYPE html><title>%(name)s is ready</title><body style="margin:0;background:%(color)s;color:#fff;font:60px sans-serif">
%(name)s<br><video src="/v.webm" autoplay loop controls width=640></video><script>
addEventListener('keydown', async e => {
  if (e.key === 'l') { await document.documentElement.requestFullscreen(); await navigator.keyboard.lock(); document.title = 'locked'; }
  if (e.key === 'p') open('/?name=Popup', '_blank', 'width=500,height=500');
  if (e.key === 'w') close();
  if (e.key === 's') { document.cookie = 'user=me; max-age=999999'; document.title = 'signed in'; }
});
setInterval(() => fetch('/report?paused=' + document.querySelector('video').paused + '&name=%(name)s'), 300);
if (document.cookie.includes('user=me')) document.title = '%(name)s remembers me';
</script>"""


class Site(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        query = dict(urllib.parse.parse_qsl(url.query))
        kind, body = "text/html", b""
        if url.path == "/report":
            open(f"/tmp/report-{query['name']}", "w").write(query["paused"])
        elif url.path == "/v.webm":
            kind, body = "video/webm", open("/srv/v.webm", "rb").read()
        elif url.path != "/favicon.ico":
            time.sleep(float(query.get("wait", 0)))
            body = (PAGE % {"name": query.get("name", "Site"), "color": "#006400" if query.get("name") == "Popup" else "#224466"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", 8000), Site).serve_forever()
