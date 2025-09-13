$ErrorActionPreference = 'Stop'
Write-Host '[quickstart] Building and starting containers...'
docker compose up --build -d | Out-Null

Write-Host '[quickstart] Waiting for backend health...'
for ($i=0; $i -lt 30; $i++) {
  try {
    $res = Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing
    if ($res.StatusCode -eq 200) { Write-Host '[quickstart] Backend healthy.'; break }
  } catch {}
  Start-Sleep -Seconds 2
}

Write-Host '[quickstart] Verifying API chain (inspiration → outline → chapter → global-lines)...'
$insp = Invoke-RestMethod -Method POST -Uri 'http://localhost:8000/api/inspiration' -ContentType 'application/json' -Body (@{
  title='快速验证'; description='用于 quickstart 的最小灵感描述'; target_chapters=3 } | ConvertTo-Json)
$novelId = $insp.id

$outlineBody = @{ inspiration_id=$novelId; target_chapters=3; complexity='medium' } | ConvertTo-Json
$outline = Invoke-RestMethod -Method POST -Uri 'http://localhost:8000/api/outline' -ContentType 'application/json' -Body $outlineBody
$outlineId = $outline.id

$chapterBody = @{ outline_id=$outlineId; chapter_number=1 } | ConvertTo-Json
$chapter = Invoke-RestMethod -Method POST -Uri ("http://localhost:8000/api/novel/$novelId/chapter") -ContentType 'application/json' -Body $chapterBody

$gl = Invoke-RestMethod -Method GET -Uri ("http://localhost:8000/api/novel/$novelId/global-lines")

Write-Host ("[quickstart] Inspiration ID: {0}" -f $novelId)
Write-Host ("[quickstart] Outline ID:     {0}" -f $outlineId)
Write-Host ("[quickstart] Chapter length:  {0}" -f ($chapter.content.Length))
Write-Host ("[quickstart] GlobalLines ts:  {0}" -f $gl.updated_at)
Write-Host '[quickstart] Frontend: http://localhost:3000'
Write-Host '[quickstart] Done.'

