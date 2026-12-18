# フォルダ内の写真の文字を、Windows 標準の OCR でまとめて読み取る。
# PC の中だけで処理し、どこにも送らない。元の写真は読むだけ。
# 使い方: powershell -ExecutionPolicy Bypass -File tools\ocr-folder.ps1 "D:\写真のフォルダ"
# 結果は写真のフォルダの中の ocr.txt に出る。-Report を付けると見比べ用の report.html も作る。
param([Parameter(Mandatory = $true)][string]$Folder, [string]$Lang = 'ja', [switch]$Report)
$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Foundation, ContentType = WindowsRuntime]

$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
} | Select-Object -First 1
function Wait-Op($op, [type]$type) {
    $task = $asTask.MakeGenericMethod($type).Invoke($null, @($op))
    $null = $task.Wait(-1)
    $task.Result
}

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($Lang))
if (-not $engine) { throw "OCR の言語 '$Lang' が、この PC に入っていません" }

$dir = (Resolve-Path -LiteralPath $Folder).Path.TrimEnd('\')
$out = $dir
$files = @(Get-ChildItem -LiteralPath $dir -File | Where-Object { $_.Extension -match '^\.(jpe?g|png)$' } | Sort-Object Name)

# 日本語の OCR は文字の間に空白を入れるので、日本語どうしの間の空白だけ詰める
$cjk = '[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]'
$text = New-Object System.Text.StringBuilder
$rows = New-Object System.Text.StringBuilder
$withText = 0; $chars = 0; $failed = 0
$watch = [Diagnostics.Stopwatch]::StartNew()

foreach ($f in $files) {
    $body = ''
    $stream = $null
    try {
        $file = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
        $stream = Wait-Op ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $decoder = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        # 縦向きの写真は、EXIF の向きを反映してから読む
        $bitmap = Wait-Op ($decoder.GetSoftwareBitmapAsync(
            [Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8,
            [Windows.Graphics.Imaging.BitmapAlphaMode]::Premultiplied,
            [Windows.Graphics.Imaging.BitmapTransform]::new(),
            [Windows.Graphics.Imaging.ExifOrientationMode]::RespectExifOrientation,
            [Windows.Graphics.Imaging.ColorManagementMode]::DoNotColorManage)) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $result = Wait-Op ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
        $body = (($result.Lines | ForEach-Object { $_.Text -replace "(?<=$cjk) (?=$cjk)", '' }) -join "`r`n")
        $bitmap.Dispose()
    } catch {
        $failed++
        $body = "(読み取り失敗: $($_.Exception.Message))"
    } finally {
        if ($stream) { $stream.Dispose() }
    }
    if ($body -and -not $body.StartsWith('(読み取り失敗')) { $withText++; $chars += ($body -replace '\s', '').Length }

    $null = $text.AppendLine("=== $($f.Name) ===").AppendLine($body).AppendLine()
    $src = ([Uri]$f.FullName).AbsoluteUri
    $safe = [System.Security.SecurityElement]::Escape($body)
    $null = $rows.AppendLine("<section><a href=`"$src`"><img loading=`"lazy`" src=`"$src`"></a><pre><b>$([System.Security.SecurityElement]::Escape($f.Name))</b>`n$safe</pre></section>")
}

$utf8 = New-Object System.Text.UTF8Encoding($true)
[IO.File]::WriteAllText("$out\ocr.txt", $text.ToString(), $utf8)
$html = @"
<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>OCR の見比べ</title>
<style>body{font-family:system-ui;margin:20px}section{display:grid;grid-template-columns:420px 1fr;gap:20px;border-bottom:1px solid #ddd;padding:16px 0}img{width:100%}pre{white-space:pre-wrap;font:14px/1.7 system-ui;margin:0}</style>
</head><body>
$rows</body></html>
"@
if ($Report) { [IO.File]::WriteAllText("$out\report.html", $html, $utf8) }

# 読み取った本文は画面に出さず、件数だけを出す
"写真 $($files.Count) 枚 / 文字あり $withText 枚 / 合計 $chars 文字 / 失敗 $failed 枚 / $([int]$watch.Elapsed.TotalSeconds) 秒"
"出力先: $out\ocr.txt"
