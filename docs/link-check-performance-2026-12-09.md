# Documentation check performance

The Markdown link checker prunes the existing `.runtime`, `node_modules` and `.git` exclusions before descending into them. The same visible documents and local links are checked.

On Intel macOS with Python 3.10, nine alternating runs with 2,000 synthetic entries under the excluded directories took a median of 288.15 ms before and 88.96 ms after. The checks returned identical output for valid docs and rejected the same visible broken link.

The documentation check and all eleven applicable contract tests passed locally. Eight integration tests require installed pinned tools and were skipped locally.
