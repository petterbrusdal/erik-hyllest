#!/usr/bin/env python3
import http.server
import json
import os
import urllib.parse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GUESTBOOK_FILE = os.path.join(BASE_DIR, 'guestbook.json')
CLAPS_FILE = os.path.join(BASE_DIR, 'claps.json')
POLL_FILE = os.path.join(BASE_DIR, 'poll.json')
SMOKE_FILE = os.path.join(BASE_DIR, 'smoke.json')

def load_json(path, default=None):
    if default is None:
        default = []
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return default

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, ensure_ascii=False)

class Handler(http.server.SimpleHTTPRequestHandler):
    def _cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def _json_response(self, code, data):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self._cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == '/api/guestbook':
            entries = load_json(GUESTBOOK_FILE, [])
            self._json_response(200, entries)

        elif path == '/api/claps':
            data = load_json(CLAPS_FILE, {'count': 0})
            self._json_response(200, data)

        elif path == '/api/poll':
            poll_id = qs.get('id', [''])[0]
            all_polls = load_json(POLL_FILE, {})
            poll_data = all_polls.get(poll_id, {'votes': {}})
            self._json_response(200, poll_data)

        elif path == '/api/smoke':
            data = load_json(SMOKE_FILE, {'count': 0})
            self._json_response(200, data)

        else:
            super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length)

        if path == '/api/guestbook':
            try:
                data = json.loads(body)
                name = data.get('name', '').strip()[:40]
                msg = data.get('msg', '').strip()[:500]
                if name and msg:
                    entries = load_json(GUESTBOOK_FILE, [])
                    from datetime import datetime
                    entry = {
                        'name': name,
                        'msg': msg,
                        'time': datetime.now().strftime('%d. %B %Y, %H:%M').replace(
                            'January','januar').replace('February','februar').replace('March','mars').replace(
                            'April','april').replace('May','mai').replace('June','juni').replace(
                            'July','juli').replace('August','august').replace('September','september').replace(
                            'October','oktober').replace('November','november').replace('December','desember')
                    }
                    entries.append(entry)
                    save_json(GUESTBOOK_FILE, entries)
                    self._json_response(200, {'ok': True})
                    return
            except Exception:
                pass
            self._json_response(400, {'error': 'bad request'})

        elif path == '/api/claps':
            data = load_json(CLAPS_FILE, {'count': 0})
            data['count'] = data.get('count', 0) + 1
            save_json(CLAPS_FILE, data)
            self._json_response(200, data)

        elif path == '/api/poll':
            try:
                req = json.loads(body)
                poll_id = req.get('id', '')
                vote = req.get('vote')
                if poll_id and vote is not None:
                    all_polls = load_json(POLL_FILE, {})
                    if poll_id not in all_polls:
                        all_polls[poll_id] = {'votes': {}}
                    votes = all_polls[poll_id]['votes']
                    key = str(vote)
                    votes[key] = votes.get(key, 0) + 1
                    all_polls[poll_id]['votes'] = votes
                    save_json(POLL_FILE, all_polls)
                    self._json_response(200, all_polls[poll_id])
                    return
            except Exception:
                pass
            self._json_response(400, {'error': 'bad request'})

        elif path == '/api/smoke':
            data = load_json(SMOKE_FILE, {'count': 0})
            data['count'] = data.get('count', 0) + 1
            save_json(SMOKE_FILE, data)
            self._json_response(200, data)

        else:
            self.send_response(404)
            self._cors_headers()
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors_headers()
        self.end_headers()

if __name__ == '__main__':
    os.chdir(BASE_DIR)
    port = int(os.environ.get('PORT', 8000))
    server = http.server.HTTPServer(('', port), Handler)
    print(f'Server running on port {port}')
    server.serve_forever()
