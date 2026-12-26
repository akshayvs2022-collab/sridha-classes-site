import json, os, re, urllib.parse, urllib.request, urllib.error

def execute_supabase_read_calls(raw, max_calls=2):
    base = os.environ.get('SUPABASE_URL', '').strip().rstrip('/')
    key = os.environ.get('SUPABASE_ANON_KEY', '').strip()
    allow = {x.strip() for x in os.environ.get('SRIDHA_SUPABASE_READ_TABLES', '').split(',') if x.strip()}
    if not base or not key or not allow:
        print('Supabase read tools disabled: URL, anon key, or explicit table allowlist missing.')
        return []
    if not base.startswith('https://'):
        raise SystemExit('Supabase URL must use HTTPS.')
    try: payload = json.loads(raw)
    except json.JSONDecodeError as exc: raise SystemExit('Supabase tool JSON invalid: ' + str(exc))
    calls = payload.get('tool_calls') if isinstance(payload, dict) else None
    if not isinstance(calls, list) or len(calls) > max_calls: raise SystemExit('Supabase tool call list invalid or over limit.')
    results = []
    for call in calls:
        if not isinstance(call, dict) or call.get('name') != 'supabase.read_table': continue
        args = call.get('arguments', {})
        if not isinstance(args, dict): raise SystemExit('Supabase arguments must be an object.')
        table, cols, limit = args.get('table'), args.get('columns', ['id']), args.get('limit', 10)
        if not isinstance(table, str) or table not in allow: raise SystemExit('Supabase table is not allowlisted.')
        valid_columns = isinstance(cols, list) and bool(cols) and len(cols) <= 12 and (cols == ['*'] or all(isinstance(x, str) and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', x) for x in cols))
        if not valid_columns: raise SystemExit('Supabase columns invalid.')
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 25: raise SystemExit('Supabase limit must be 1..25.')
        query = urllib.parse.urlencode({'select': ','.join(cols), 'limit': str(limit)})
        url = base + '/rest/v1/' + urllib.parse.quote(table, safe='') + '?' + query
        req = urllib.request.Request(url, headers={'apikey': key, 'Accept': 'application/json'}, method='GET')
        try:
            with urllib.request.urlopen(req, timeout=15) as response: rows = json.loads(response.read())
        except urllib.error.HTTPError as exc: raise SystemExit('Supabase read failed HTTP ' + str(exc.code) + '; verify anon-key RLS SELECT policy.')
        except (urllib.error.URLError, TimeoutError): raise SystemExit('Supabase read timed out.')
        if not isinstance(rows, list): raise SystemExit('Unexpected Supabase response shape.')
        results.append({'tool': 'supabase.read_table', 'table': table, 'rows': rows[:limit]})
    print('Executed ' + str(len(results)) + ' bounded Supabase read-only call(s).')
    return results
