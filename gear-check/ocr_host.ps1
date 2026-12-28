# Reads image paths from stdin, writes recognized lines (x0 y0 x1 y1 text) and then "##END". Windows' own offline recognizer.
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=New-Object Text.UTF8Encoding($false)
[Console]::InputEncoding=New-Object Text.UTF8Encoding($false)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
[void][Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime]
[void][Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
[void][Windows.Globalization.Language,Windows.Foundation,ContentType=WindowsRuntime]
$m=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Wait-Op($o,$t){$k=$m.MakeGenericMethod($t).Invoke($null,@($o));[void]$k.Wait(-1);$k.Result}
$e=$null
foreach($g in 'zh-Hant-TW','zh-Hans-CN'){ if(-not $e){ $e=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($g)) } }
if(-not $e){ [Console]::WriteLine('##NOLANG'); exit 1 }
[Console]::WriteLine('##READY')
while($null -ne ($p=[Console]::In.ReadLine())){
  if($p -eq 'exit'){ break }
  try{
    $f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p)) ([Windows.Storage.StorageFile])
    $s=Wait-Op ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $d=Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $b=Wait-Op ($d.GetSoftwareBitmapAsync([Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8,[Windows.Graphics.Imaging.BitmapAlphaMode]::Premultiplied)) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $r=Wait-Op ($e.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult]); $s.Dispose()
    foreach($l in $r.Lines){$x0=1e9;$y0=1e9;$x1=0;$y1=0
      foreach($q in $l.Words){$c=$q.BoundingRect;$x0=[Math]::Min($x0,$c.X);$y0=[Math]::Min($y0,$c.Y);$x1=[Math]::Max($x1,$c.X+$c.Width);$y1=[Math]::Max($y1,$c.Y+$c.Height)}
      [Console]::WriteLine(("{0:0}`t{1:0}`t{2:0}`t{3:0}`t{4}" -f $x0,$y0,$x1,$y1,($l.Text -replace ' ','')))}
  }catch{ [Console]::WriteLine('##ERR '+$_.Exception.Message) }
  [Console]::WriteLine('##END')
}
