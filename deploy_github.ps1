# One-Click GitHub Upload Script for 'nrkproject'
param(
    [Parameter(Mandatory=$true)]
    [string]$GitHubUsername
)

Write-Host "Initializing Git repository for nrkproject..." -ForegroundColor Cyan
git init
git add .
git commit -m "Deploy complete Devkrapa Corridor 3D Township (Web + Blender + Data)"
git branch -M main

$remoteUrl = "https://github.com/$GitHubUsername/nrkproject.git"
git remote remove origin 2>$null
git remote add origin $remoteUrl

Write-Host "Pushing to $remoteUrl ..." -ForegroundColor Yellow
git push -u origin main --force

Write-Host "`nDone! Now enable GitHub Pages in repo Settings -> Pages -> Branch: main -> Save." -ForegroundColor Green
Write-Host "Live URL: https://$GitHubUsername.github.io/nrkproject/" -ForegroundColor Green
