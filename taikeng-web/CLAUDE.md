# TaiKeng Web (ทายเก่ง)

## Rules

- Never run `git push` (or anything that pushes: force push, new branch, tag, PR creation) unless the user explicitly orders it in that message. A past approval does not carry over.
- Commit only when asked.
- Windows PowerShell blocks `npm.ps1`; use `npm.cmd` in commands given to the user.
- Do not use emoji in the UI; icons come from `lucide-react` through `src/components/Icon.tsx`.
- Data packs in `public/data` are generated: run `npm run data` after changing `../data`.
