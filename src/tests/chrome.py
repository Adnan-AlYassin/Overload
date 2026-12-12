# Finds Google Chrome on macOS or Linux. Set CHROME=/path/to/chrome to override.
import os, shutil

def _find():
    env = os.environ.get('CHROME')
    if env:
        return env
    for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              os.path.expanduser('~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
              '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable']:
        if os.path.exists(p):
            return p
    w = shutil.which('google-chrome') or shutil.which('google-chrome-stable')
    if w:
        return w
    raise SystemExit('Google Chrome not found. Install it, or set CHROME=/path/to/chrome')

CHROME = _find()

# Chrome on macOS supports Web Share, so the app would open the share sheet
# (backup, share card) instead of downloading. Turn it off so tests behave like Linux.
ARGS = ['--no-sandbox', '--disable-features=WebShare']
