# Prepara o Python portatil DENTRO da pasta do projeto (pasta "python"). Precisa de internet so desta vez.
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
try { Start-Transcript -Path (Join-Path (Split-Path -Parent $PSScriptRoot) "fgc_instalacao.log") -Force | Out-Null } catch {}

$raiz = Split-Path -Parent $PSScriptRoot
$pasta = Join-Path $raiz "python"
$zip = Join-Path $env:TEMP "python-embed.zip"
$ok = $false
foreach ($v in "3.13.1", "3.12.8", "3.12.7", "3.11.9") {
    try {
        Write-Host "Baixando o Python $v portatil..."
        Invoke-WebRequest "https://www.python.org/ftp/python/$v/python-$v-embed-amd64.zip" -OutFile $zip
        $ok = $true
        break
    } catch {
        Write-Host "Nao deu certo com a versao $v, tentando outra..."
    }
}
if (-not $ok) { Write-Host "Falha no download (a rede pode estar bloqueando o python.org)."; exit 1 }

New-Item -ItemType Directory -Force -Path $pasta | Out-Null
Expand-Archive -Path $zip -DestinationPath $pasta -Force
$pth = Get-ChildItem $pasta -Filter "python*._pth" | Select-Object -First 1
$nome = $pth.BaseName
Set-Content -Path $pth.FullName -Encoding ASCII -Value @("$nome.zip", ".", "Lib\site-packages", "import site")

$py = Join-Path $pasta "python.exe"
Write-Host "Instalando pip e Flask..."
Invoke-WebRequest "https://bootstrap.pypa.io/get-pip.py" -OutFile (Join-Path $pasta "get-pip.py")
& $py (Join-Path $pasta "get-pip.py")
& $py -m pip install flask pytest pytest-cov
& $py -c "import flask; print('Flask OK')"
