#!/usr/bin/env python
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == '__main__':
    from backend import app
    app.run(host='0.0.0.0', port=5000, debug=True)
