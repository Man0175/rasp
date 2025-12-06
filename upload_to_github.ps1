# PowerShell script for uploading project to GitHub
# Usage: .\upload_to_github.ps1

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Upload to GitHub" -ForegroundColor Cyan
Write-Host "  Repository: https://github.com/Man0175/rasp" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Git is installed
$gitInstalled = $false
try {
    $null = git --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        $gitInstalled = $true
        $gitVersion = git --version
        Write-Host "[OK] Git installed: $gitVersion" -ForegroundColor Green
    }
} catch {
    $gitInstalled = $false
}

if (-not $gitInstalled) {
    Write-Host "[ERROR] Git is not installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Install Git for Windows:" -ForegroundColor Yellow
    Write-Host "1. Download: https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "2. Install with default settings" -ForegroundColor Yellow
    Write-Host "3. Restart PowerShell and run script again" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Or use GitHub Desktop: https://desktop.github.com/" -ForegroundColor Yellow
    Write-Host "Or upload via web interface: https://github.com/Man0175/rasp" -ForegroundColor Yellow
    exit 1
}

# Change to project directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir
Write-Host "[INFO] Working directory: $scriptDir" -ForegroundColor Cyan
Write-Host ""

# Check if repository is initialized
if (-not (Test-Path .git)) {
    Write-Host "[INFO] Initializing Git repository..." -ForegroundColor Yellow
    git init
    git branch -M main
    Write-Host "[OK] Repository initialized" -ForegroundColor Green
} else {
    Write-Host "[OK] Git repository already initialized" -ForegroundColor Green
}

# Setup remote
$remoteUrl = "https://github.com/Man0175/rasp.git"
$currentRemote = git remote get-url origin 2>$null

if ($LASTEXITCODE -ne 0) {
    Write-Host "[INFO] Setting up remote..." -ForegroundColor Yellow
    git remote add origin $remoteUrl
    Write-Host "[OK] Remote configured: $remoteUrl" -ForegroundColor Green
} elseif ($currentRemote -ne $remoteUrl) {
    Write-Host "[INFO] Updating remote URL..." -ForegroundColor Yellow
    git remote set-url origin $remoteUrl
    Write-Host "[OK] Remote updated: $remoteUrl" -ForegroundColor Green
} else {
    Write-Host "[OK] Remote already configured: $remoteUrl" -ForegroundColor Green
}

Write-Host ""

# Check status
Write-Host "[INFO] Checking changes..." -ForegroundColor Cyan
git status --short

# Add all files
Write-Host ""
Write-Host "[INFO] Adding files..." -ForegroundColor Cyan
git add .

# Check if there's anything to commit
$status = git status --porcelain
if ([string]::IsNullOrWhiteSpace($status)) {
    Write-Host "[INFO] No changes to commit (maybe already committed)" -ForegroundColor Yellow
    
    # Check if there are any commits
    $commitCount = git rev-list --count HEAD 2>$null
    if ($commitCount -eq 0) {
        Write-Host "[WARN] Repository is empty, creating first commit..." -ForegroundColor Yellow
        git commit -m "Initial commit: Raspberry Pi Power Monitor Bot" --allow-empty
    }
} else {
    Write-Host "[OK] Files added" -ForegroundColor Green
    
    # Create commit
    Write-Host ""
    Write-Host "[INFO] Creating commit..." -ForegroundColor Cyan
    $commitMessage = "Update: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
    
    # Check if there are any commits
    $commitCount = git rev-list --count HEAD 2>$null
    if ($commitCount -eq 0) {
        $commitMessage = "Initial commit: Raspberry Pi Power Monitor Bot"
    }
    
    git commit -m $commitMessage
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Commit created: $commitMessage" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] Failed to create commit" -ForegroundColor Red
        exit 1
    }
}

# Push to GitHub
Write-Host ""
Write-Host "[INFO] Pushing to GitHub..." -ForegroundColor Cyan
Write-Host ""

$branch = git branch --show-current
if ([string]::IsNullOrWhiteSpace($branch)) {
    $branch = "main"
}

try {
    $pushOutput = git push -u origin $branch 2>&1
    $pushOutput | ForEach-Object {
        if ($_ -match "error|fatal") {
            Write-Host $_ -ForegroundColor Red
        } else {
            Write-Host $_ -ForegroundColor White
        }
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "==========================================" -ForegroundColor Green
        Write-Host "[OK] Successfully uploaded to GitHub!" -ForegroundColor Green
        Write-Host "==========================================" -ForegroundColor Green
        Write-Host ""
        Write-Host "Repository: https://github.com/Man0175/rasp" -ForegroundColor Cyan
        Write-Host "Branch: $branch" -ForegroundColor Cyan
        Write-Host ""
    } else {
        Write-Host ""
        Write-Host "[ERROR] Failed to push to GitHub" -ForegroundColor Red
        Write-Host ""
        Write-Host "Possible reasons:" -ForegroundColor Yellow
        Write-Host "1. No access to repository (check permissions)" -ForegroundColor Yellow
        Write-Host "2. Repository doesn't exist or is not accessible" -ForegroundColor Yellow
        Write-Host "3. No internet connection" -ForegroundColor Yellow
        Write-Host "4. Authentication required (setup SSH keys or Personal Access Token)" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Try manually:" -ForegroundColor Yellow
        Write-Host "  git push -u origin $branch" -ForegroundColor White
        exit 1
    }
} catch {
    Write-Host ""
    Write-Host "[ERROR] Error: $_" -ForegroundColor Red
    exit 1
}
