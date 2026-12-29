param(
  [Parameter(Mandatory=$true)][string]$ListFile,
  [Parameter(Mandatory=$true)][string]$OutJson
)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]
function Await($WinRtTask, $ResultType) {
  $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
  $netTask = $asTask.Invoke($null, @($WinRtTask))
  $netTask.Wait(-1) | Out-Null
  $netTask.Result
}

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if (-not $engine) { Write-Error "NO_OCR_ENGINE"; exit 1 }

$results = New-Object System.Collections.ArrayList
foreach ($p in (Get-Content -LiteralPath $ListFile -Encoding UTF8)) {
  if (-not $p -or -not $p.Trim()) { continue }
  $path = $p.Trim()
  try {
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($path)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
    $lines = New-Object System.Collections.ArrayList
    foreach ($ln in $res.Lines) {
      $r = $ln.BoundingRect
      [void]$lines.Add([pscustomobject]@{
        text = $ln.Text
        x = [int]$r.X; y = [int]$r.Y; w = [int]$r.Width; h = [int]$r.Height
      })
    }
    [void]$results.Add([pscustomobject]@{
      file = $path
      width = [int]$bitmap.PixelWidth
      height = [int]$bitmap.PixelHeight
      lines = @($lines)
    })
    $stream.Dispose()
  } catch {
    [void]$results.Add([pscustomobject]@{
      file = $path
      error = $_.Exception.Message
    })
  }
}

# 输出 JSON（PS5.1：多元素即数组；单元素会塌缩，由 Python 端兜底）
$arr = @($results)
$json = ConvertTo-Json -InputObject $arr -Depth 8
[System.IO.File]::WriteAllText($OutJson, $json, (New-Object System.Text.UTF8Encoding($false)))
Write-Output ("OK pages=" + $arr.Count + " json=" + $json.Length)
