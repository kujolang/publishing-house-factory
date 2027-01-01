#!/bin/sh
# Optional EPUB validator. Requires Java and curl.
set -eu
cd "$(dirname "$0")/.."
mkdir -p .runtime
stage=$(mktemp -d .runtime/books.XXXXXXXX)
trap 'rm -rf "$stage"' EXIT
curl -fsSL --max-time 120 --max-filesize 60000000 https://github.com/w3c/epubcheck/releases/download/v5.4.0/epubcheck-5.4.0.zip -o "$stage/check.zip"
echo "33350c61038e71dfb3d45a76aed04bf5481e6d5500cb780f6e98db8bbd15a28c  $stage/check.zip" | shasum -a 256 -c -
unzip -qo "$stage/check.zip" -d "$stage"
test ! -e .runtime/epubcheck-5.4.0
mv "$stage/epubcheck-5.4.0" .runtime/
java -jar .runtime/epubcheck-5.4.0/epubcheck.jar --version
