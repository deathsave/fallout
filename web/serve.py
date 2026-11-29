#!/usr/bin/env python
"""Build the docs and serve them at http://localhost:8000, rebuilding on edits."""
import subprocess
from livereload import Server


def rebuild():
    subprocess.run(['mkdocs', 'build', '--quiet'], check=False)


rebuild()

server = Server()
server.watch('docs/', rebuild, delay=0.5)
server.watch('mkdocs.yml', rebuild, delay=0.5)
# the build pages pull in the machine config
server.watch('config/', rebuild, delay=0.5)
server.serve(root='site', host='localhost', port=8000)
