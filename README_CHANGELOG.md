# Changelog generator

This bounty solution creates a categorized `CHANGELOG.md` from Git history. It
uses the latest reachable tag as the lower boundary; when no tag exists it uses
the complete history. Conventional commit prefixes are mapped to `Added`,
`Fixed`, `Changed`, and `Removed`, while unrecognized subjects are retained under
`Changed`.

## Usage

1. Copy `changelog.py` and `changelog.sh` into a Git repository.
2. Run `bash changelog.sh --output CHANGELOG.md`.
3. Review the generated Markdown and commit it.

On Windows without Bash, run `python changelog.py --output CHANGELOG.md`.

An explicit tag can be supplied when the default latest reachable tag is not the
desired boundary:

```bash
bash changelog.sh --since-tag v1.2.0 --output CHANGELOG.md
```

The generator does not contact a network, execute repository code, or include
commit bodies. It reads only Git metadata and writes the requested Markdown file.
