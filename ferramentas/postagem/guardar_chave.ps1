# Guarda a chave do Buffer cifrada (so este usuario do Windows abre). A chave nao aparece na tela.
$pasta = Join-Path $HOME '.shorts3d'
New-Item -ItemType Directory -Force $pasta | Out-Null
while ($true) {
    $s = Read-Host 'Cole a chave do Buffer e aperte Enter' -AsSecureString
    $t = (New-Object Net.NetworkCredential('', $s)).Password.Trim()
    if ($t -match '^[A-Za-z0-9_\-\.\/\+=]{20,}$') { break }
    Write-Host 'Isso nao e a chave (veio vazia ou com bolinhas no lugar das letras). Copie de novo e cole aqui.' -ForegroundColor Yellow
}
ConvertTo-SecureString $t -AsPlainText -Force | ConvertFrom-SecureString | Set-Content -Encoding ascii (Join-Path $pasta 'buffer.txt')
$t = $null
Write-Host 'Chave guardada.' -ForegroundColor Green
