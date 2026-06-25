param(
  [int]$Port = 8096,
  [switch]$OpenFirewall
)

$ErrorActionPreference = "Continue"

Write-Host "== System =="
Get-ComputerInfo -Property OsName,OsVersion,CsName | Format-List

Write-Host "== Jellyfin Process =="
Get-Process -Name "jellyfin*" -ErrorAction SilentlyContinue |
  Select-Object ProcessName,Id,Path,StartTime,Responding,CPU,WorkingSet |
  Format-List

Write-Host "== Network Profiles =="
Get-NetConnectionProfile -ErrorAction SilentlyContinue |
  Select-Object Name,InterfaceAlias,NetworkCategory,IPv4Connectivity,IPv6Connectivity |
  Format-Table -AutoSize

Write-Host "== IP Addresses =="
Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
  Where-Object { $_.IPAddress -notlike "169.254.*" } |
  Select-Object InterfaceAlias,IPAddress,PrefixLength |
  Format-Table -AutoSize

Write-Host "== Listeners =="
$ports = @($Port, 8096, 8920) | Sort-Object -Unique
Get-NetTCPConnection -LocalPort $ports -State Listen -ErrorAction SilentlyContinue |
  Select-Object LocalAddress,LocalPort,OwningProcess |
  Format-Table -AutoSize

Write-Host "== Firewall Rules =="
Get-NetFirewallRule -ErrorAction SilentlyContinue |
  Where-Object { $_.DisplayName -like "*Jellyfin*" -or $_.DisplayName -like "*$Port*" } |
  Select-Object DisplayName,Enabled,Direction,Action,Profile |
  Format-Table -AutoSize

if ($OpenFirewall) {
  Write-Host "== Opening Local Firewall Ports =="
  $isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  if (-not $isAdmin) {
    Write-Warning "Run PowerShell as Administrator to add firewall rules."
  } else {
    New-NetFirewallRule -DisplayName "Jellyfin HTTP $Port" -Direction Inbound -Action Allow -Protocol TCP -LocalPort $Port -Profile Private,Domain -ErrorAction SilentlyContinue | Out-Null
    New-NetFirewallRule -DisplayName "Jellyfin Discovery 7359 UDP" -Direction Inbound -Action Allow -Protocol UDP -LocalPort 7359 -Profile Private,Domain -ErrorAction SilentlyContinue | Out-Null
    Write-Host "Firewall rules requested for TCP $Port and UDP 7359 on Private/Domain profiles."
  }
}

Write-Host "== HTTP Probe =="
$urls = New-Object System.Collections.Generic.List[string]
$urls.Add("http://127.0.0.1:$Port/System/Info/Public")
$urls.Add("http://localhost:$Port/System/Info/Public")
Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
  Where-Object { $_.IPAddress -notlike "169.254.*" -and $_.IPAddress -ne "127.0.0.1" } |
  ForEach-Object { $urls.Add("http://$($_.IPAddress):$Port/System/Info/Public") }

foreach ($url in ($urls | Select-Object -Unique)) {
  try {
    $response = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 5
    Write-Host "OK   $url HTTP $($response.StatusCode) $($response.Content)"
  } catch {
    Write-Host "FAIL $url $($_.Exception.Message)"
  }
}

Write-Host "== Recent Logs =="
$logRoots = @(
  "$env:ProgramData\Jellyfin\Server\log",
  "$env:LOCALAPPDATA\Jellyfin\log"
) | Where-Object { Test-Path $_ }

foreach ($root in $logRoots) {
  Write-Host "-- $root"
  Get-ChildItem $root -Filter "*.log" -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 5 Name,LastWriteTime,Length |
    Format-Table -AutoSize
}
