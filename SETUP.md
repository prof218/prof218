# Dynamic GitHub Profile Setup

This package updates your profile README with the newest public repositories and recent public commits using GitHub Actions.

## Files
- `README.md` — Profile landing page with dynamic section markers.
- `scripts/update_profile.py` — Reads public repository/commit information from the GitHub REST API and updates the README.
- `.github/workflows/update-profile.yml` — Runs manually, every 6 hours, and on relevant pushes to `main`.

## Install
1. Open https://github.com/prof218/prof218 (create this repository if it doesn't exist).
2. Download/unzip this package.
3. Upload the files and folders to the root of `prof218/prof218`, preserving the `.github/workflows/` and `scripts/` paths.
4. Ensure the default branch is `main`. If it is `master` or another branch, change the workflow's `branches` entry to match.
5. In the profile repository, open **Settings → Actions → General → Workflow permissions** and allow **Read and write permissions**.
6. Open **Actions → Update Dynamic GitHub Profile → Run workflow** to trigger the first update.
7. Check the workflow run and then visit https://github.com/prof218.

## What updates automatically
- Latest six non-fork public repositories (excluding the profile README repository), sorted by last push.
- Up to ten recent public commits gathered from the eight most recently active public repositories.
- GitHub stats, language and streak cards are external dynamic images; they refresh when their services/cache refresh.

## Notes / limitations
- Private repositories and private commits are not shown.
- GitHub API can occasionally hit rate limits; Actions uses its built-in `GITHUB_TOKEN`.
- The scheduled refresh runs every six hours. GitHub may delay scheduled workflows during high load.
- Stats cards and contribution graph depend on third-party services, so their uptime and cache timing are not guaranteed.
- This workflow updates README content; it does not automatically pin repositories on your GitHub profile. Pinned repositories are configured separately in GitHub UI.
