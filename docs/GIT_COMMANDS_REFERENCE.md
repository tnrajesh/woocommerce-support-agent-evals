# Git Commands Reference

Complete guide to Git commands for this repository, from initialization to advanced workflows.

## 📚 Table of Contents

1. [Initial Setup](#initial-setup)
2. [Daily Workflow](#daily-workflow)
3. [Branching](#branching)
4. [Remote Operations](#remote-operations)
5. [Viewing History](#viewing-history)
6. [Undoing Changes](#undoing-changes)
7. [Advanced Operations](#advanced-operations)
8. [GitHub Specific](#github-specific)
9. [Troubleshooting](#troubleshooting)

---

## Initial Setup

### Initialize a New Repository

```bash
# Initialize git in current directory
git init

# Check git status
git status
```

### Configure Git (First Time Setup)

```bash
# Set your name (global config)
git config --global user.name "Your Name"

# Set your email (global config)
git config --global user.email "your.email@example.com"

# Set default branch name to 'main'
git config --global init.defaultBranch main

# View all configurations
git config --list

# View specific config
git config user.name
git config user.email
```

### Connect to Remote Repository

```bash
# Add remote repository
git remote add origin https://github.com/tnrajesh/woocommerce-support-agent-evals.git

# Verify remote
git remote -v

# Change remote URL (if needed)
git remote set-url origin https://github.com/tnrajesh/new-repo.git

# Remove remote
git remote remove origin
```

### First Commit and Push

```bash
# Check what files will be added
git status

# Add all files
git add .

# Or add specific files
git add filename.py
git add docs/*.md

# Commit with message
git commit -m "Initial commit: Project setup"

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main

# Subsequent pushes (after first push)
git push
```

---

## Daily Workflow

### Check Status

```bash
# See modified, staged, and untracked files
git status

# Short format
git status -s

# See what files are being ignored
git status --ignored
```

### Stage Changes

```bash
# Stage all changes
git add .

# Stage specific file
git add path/to/file.py

# Stage all Python files
git add "*.py"

# Stage all files in a directory
git add docs/

# Stage only modified files (not new files)
git add -u

# Interactive staging
git add -i

# Stage parts of a file (patch mode)
git add -p
```

### Commit Changes

```bash
# Commit with message
git commit -m "Add confidence interval calculations"

# Commit with detailed message (opens editor)
git commit

# Commit all modified files (skip staging)
git commit -am "Quick fix"

# Amend last commit (change message or add files)
git commit --amend

# Amend without changing message
git commit --amend --no-edit
```

### Push Changes

```bash
# Push to remote
git push

# Push and set upstream
git push -u origin branch-name

# Force push (DANGEROUS - use carefully)
git push --force

# Safer force push (checks remote hasn't changed)
git push --force-with-lease
```

### Pull Changes

```bash
# Pull changes from remote
git pull

# Pull with rebase (cleaner history)
git pull --rebase

# Pull specific branch
git pull origin main

# Fetch without merging
git fetch

# Fetch all branches
git fetch --all
```

---

## Branching

### Create and Switch Branches

```bash
# List all branches
git branch

# List all branches (including remote)
git branch -a

# Create new branch
git branch feature/new-feature

# Switch to branch
git checkout feature/new-feature

# Create and switch in one command
git checkout -b feature/new-feature

# Modern way (Git 2.23+)
git switch feature/new-feature
git switch -c feature/new-feature  # Create and switch
```

### Merge Branches

```bash
# Merge branch into current branch
git merge feature/new-feature

# Merge without fast-forward (keeps branch history)
git merge --no-ff feature/new-feature

# Abort merge if conflicts
git merge --abort

# See merge conflicts
git diff
```

### Delete Branches

```bash
# Delete local branch (safe - only if merged)
git branch -d feature/old-feature

# Force delete local branch
git branch -D feature/old-feature

# Delete remote branch
git push origin --delete feature/old-feature

# Prune deleted remote branches
git fetch --prune
```

### Rename Branch

```bash
# Rename current branch
git branch -m new-name

# Rename any branch
git branch -m old-name new-name

# Update remote after rename
git push origin -u new-name
git push origin --delete old-name
```

---

## Remote Operations

### Manage Remotes

```bash
# List remotes
git remote -v

# Add remote
git remote add origin https://github.com/user/repo.git

# Add second remote (e.g., upstream)
git remote add upstream https://github.com/original/repo.git

# Change remote URL
git remote set-url origin https://github.com/user/new-repo.git

# Remove remote
git remote remove origin

# Rename remote
git remote rename origin upstream

# Show remote details
git remote show origin
```

### Sync with Remote

```bash
# Fetch all remotes
git fetch --all

# Fetch specific remote
git fetch origin

# Fetch and prune deleted branches
git fetch --prune

# Pull from specific remote/branch
git pull origin main

# Push to specific remote/branch
git push origin feature-branch

# Push all branches
git push --all

# Push tags
git push --tags
```

---

## Viewing History

### View Commits

```bash
# View commit history
git log

# One line per commit
git log --oneline

# Last N commits
git log -5

# With file changes
git log --stat

# With actual changes
git log -p

# Graph view
git log --graph --oneline --all

# Pretty format
git log --pretty=format:"%h - %an, %ar : %s"

# Commits by author
git log --author="Your Name"

# Commits in date range
git log --since="2024-01-01" --until="2024-12-31"

# Commits affecting specific file
git log -- path/to/file.py
```

### View Changes

```bash
# See unstaged changes
git diff

# See staged changes
git diff --staged

# Compare branches
git diff main..feature-branch

# Compare specific commits
git diff commit1 commit2

# See changes in specific file
git diff path/to/file.py

# Word-level diff
git diff --word-diff

# See who changed what (blame)
git blame path/to/file.py
```

### Search History

```bash
# Search in commit messages
git log --grep="bug fix"

# Search in code changes
git log -S "function_name"

# Show commits that changed specific file
git log --follow path/to/file.py

# Find when a bug was introduced
git bisect start
git bisect bad  # Current version is bad
git bisect good commit-hash  # This version was good
# Git will help you binary search through history
```

---

## Undoing Changes

### Discard Changes

```bash
# Discard unstaged changes in file
git checkout -- path/to/file.py

# Discard all unstaged changes
git checkout -- .

# Modern way
git restore path/to/file.py
git restore .

# Unstage file (keep changes)
git reset HEAD path/to/file.py

# Modern way
git restore --staged path/to/file.py
```

### Undo Commits

```bash
# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (keep changes in working directory)
git reset HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1

# Undo last N commits
git reset --soft HEAD~3

# Revert a commit (creates new commit)
git revert commit-hash

# Revert merge commit
git revert -m 1 merge-commit-hash
```

### Clean Working Directory

```bash
# Remove untracked files (dry run)
git clean -n

# Remove untracked files
git clean -f

# Remove untracked files and directories
git clean -fd

# Remove ignored files too
git clean -fdx
```

---

## Advanced Operations

### Stashing

```bash
# Stash current changes
git stash

# Stash with message
git stash save "Work in progress"

# List stashes
git stash list

# Apply most recent stash
git stash apply

# Apply and remove stash
git stash pop

# Apply specific stash
git stash apply stash@{2}

# Show stash contents
git stash show -p stash@{0}

# Drop stash
git stash drop stash@{0}

# Clear all stashes
git stash clear

# Stash untracked files too
git stash -u
```

### Cherry-picking

```bash
# Apply specific commit to current branch
git cherry-pick commit-hash

# Cherry-pick without committing
git cherry-pick -n commit-hash

# Cherry-pick range of commits
git cherry-pick commit1..commit2

# Abort cherry-pick
git cherry-pick --abort
```

### Rebasing

```bash
# Rebase current branch onto main
git rebase main

# Interactive rebase (last 3 commits)
git rebase -i HEAD~3

# Continue after resolving conflicts
git rebase --continue

# Skip current commit
git rebase --skip

# Abort rebase
git rebase --abort

# Rebase onto specific commit
git rebase --onto new-base old-base branch
```

### Tagging

```bash
# List tags
git tag

# Create lightweight tag
git tag v1.0.0

# Create annotated tag (recommended)
git tag -a v1.0.0 -m "Version 1.0.0 release"

# Tag specific commit
git tag -a v1.0.0 commit-hash -m "Release"

# Push tag to remote
git push origin v1.0.0

# Push all tags
git push --tags

# Delete local tag
git tag -d v1.0.0

# Delete remote tag
git push origin --delete v1.0.0

# Checkout specific tag
git checkout v1.0.0
```

---

## GitHub Specific

### Clone Repository

```bash
# Clone repository
git clone https://github.com/tnrajesh/woocommerce-support-agent-evals.git

# Clone to specific directory
git clone https://github.com/tnrajesh/repo.git my-folder

# Clone specific branch
git clone -b branch-name https://github.com/tnrajesh/repo.git

# Shallow clone (only recent history)
git clone --depth 1 https://github.com/tnrajesh/repo.git
```

### Fork Workflow

```bash
# Add original repository as upstream
git remote add upstream https://github.com/original-owner/repo.git

# Fetch upstream
git fetch upstream

# Merge upstream changes
git merge upstream/main

# Or rebase onto upstream
git rebase upstream/main

# Push to your fork
git push origin main
```

### Pull Requests

```bash
# Create feature branch
git checkout -b feature/my-feature

# Make changes and commit
git add .
git commit -m "Add new feature"

# Push to your fork
git push origin feature/my-feature

# Then create PR on GitHub web interface

# After PR is merged, update local
git checkout main
git pull origin main
git branch -d feature/my-feature
```

---

## Troubleshooting

### Common Issues

```bash
# Resolve merge conflicts
git status  # See conflicted files
# Edit files to resolve conflicts
git add resolved-file.py
git commit

# Fix wrong commit message
git commit --amend -m "Correct message"

# Undo pushed commit (create revert commit)
git revert HEAD
git push

# Recover deleted branch
git reflog  # Find commit hash
git checkout -b recovered-branch commit-hash

# Fix detached HEAD
git checkout main

# Remove file from Git but keep locally
git rm --cached filename

# Ignore already-tracked file
git rm --cached filename
# Add to .gitignore
echo "filename" >> .gitignore
git commit -am "Stop tracking filename"
```

### Reset to Remote State

```bash
# Discard all local changes and match remote
git fetch origin
git reset --hard origin/main

# Warning: This deletes all uncommitted changes!
```

### Recover Lost Work

```bash
# See all reference changes
git reflog

# Recover lost commit
git checkout -b recovery commit-hash

# Recover deleted stash
git fsck --lost-found
```

---

## Best Practices for This Project

### Commit Messages

```bash
# Good commit message format:
git commit -m "Type: Brief description

Optional longer description
- Detail 1
- Detail 2

Closes #123"

# Types:
# feat: New feature
# fix: Bug fix
# docs: Documentation changes
# test: Test changes
# refactor: Code refactoring
# chore: Build/tooling changes
```

### Before Pushing

```bash
# Always check status
git status

# Review your changes
git diff

# Run tests
pytest tests/

# Pull latest changes first
git pull --rebase

# Then push
git push
```

### Working with Confidence Intervals

```bash
# Create feature branch
git checkout -b feature/improve-ci-calculation

# Make changes
# ... edit files ...

# Stage changes
git add evals/utils/confidence_intervals.py
git add tests/test_confidence_intervals.py

# Commit with descriptive message
git commit -m "feat: Add bootstrap CI for small samples

- Implement bootstrap resampling for n < 30
- Add 17 new tests for bootstrap method
- Update documentation in 02_hierarchical_cis.md"

# Push to remote
git push -u origin feature/improve-ci-calculation

# Create PR on GitHub
# After review and merge, update main
git checkout main
git pull
git branch -d feature/improve-ci-calculation
```

---

## Quick Reference Card

```bash
# Daily Workflow
git status                 # Check status
git add .                  # Stage all changes
git commit -m "message"    # Commit changes
git push                   # Push to remote
git pull                   # Pull from remote

# Branching
git checkout -b branch     # Create & switch branch
git merge branch           # Merge branch
git branch -d branch       # Delete branch

# Undo
git restore file           # Discard changes
git reset HEAD~1           # Undo last commit (keep changes)
git reset --hard HEAD~1    # Undo last commit (discard changes)

# View
git log --oneline          # View history
git diff                   # View changes
git status                 # View status

# Remote
git clone url              # Clone repository
git remote -v              # List remotes
git push origin branch     # Push branch
git pull origin branch     # Pull branch

# Stash
git stash                  # Stash changes
git stash pop              # Apply & remove stash
git stash list             # List stashes
```

---

## Aliases (Optional)

Add these to `~/.gitconfig` for shortcuts:

```ini
[alias]
    st = status
    co = checkout
    br = branch
    ci = commit
    unstage = reset HEAD --
    last = log -1 HEAD
    visual = log --graph --oneline --all
    amend = commit --amend --no-edit
```

Then use:
```bash
git st          # Instead of git status
git co main     # Instead of git checkout main
git visual      # View graph
```

---

## Emergency Commands

```bash
# "Oh no, I committed to main instead of a branch!"
git branch feature/my-work  # Create branch with current state
git reset --hard HEAD~1     # Remove commit from main
git checkout feature/my-work  # Switch to branch

# "I need to undo my last push!"
git revert HEAD             # Create revert commit
git push                    # Push revert

# "I accidentally deleted everything!"
git reflog                  # Find the commit before deletion
git checkout commit-hash    # Restore from that commit

# "My branch is completely messed up!"
git fetch origin
git reset --hard origin/main  # Match remote exactly
```

---

## Resources

- **Official Git Documentation**: https://git-scm.com/doc
- **GitHub Guides**: https://guides.github.com/
- **Git Cheat Sheet**: https://education.github.com/git-cheat-sheet-education.pdf
- **Interactive Git Tutorial**: https://learngitbranching.js.org/

---

## For This Repository

**Repository URL**: https://github.com/tnrajesh/woocommerce-support-agent-evals

**Quick Setup**:
```bash
git clone https://github.com/tnrajesh/woocommerce-support-agent-evals.git
cd woocommerce-support-agent-evals
# Start working!
```

**Protected Files** (in .gitignore):
- Resume files (`*resume*.md`, `*CV*.md`)
- Environment files (`.env`)
- Test reports (`reports/*.html`)
- Logs (`logs/*.log`)

**Remember**:
- Always `git pull` before starting work
- Commit often with clear messages
- Test before pushing
- Use branches for features
- Keep `main` stable
