---
type: Fixed
---
- **On Windows, a bar exactly on half a block drew one block short**
  ([#53](https://github.com/regisdias/claude-code-statusline/issues/53)). At 85%, 45%, 25%… the
  PowerShell side rounded half to even and drew 8 blocks where the shell drew 9. Both now round half up.
