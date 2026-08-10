$dir = Join-Path $PSScriptRoot "..\public\icons"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Add-Type -AssemblyName System.Drawing

foreach ($size in @(16, 48, 128)) {
  $bmp = New-Object System.Drawing.Bitmap($size, $size)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = "AntiAlias"
  $g.Clear([System.Drawing.Color]::FromArgb(255, 26, 26, 27))
  $brush = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 69, 0))
  $margin = [math]::Max(1, [math]::Floor($size * 0.15))
  $diameter = $size - 2 * $margin
  $g.FillEllipse($brush, $margin, $margin, $diameter, $diameter)
  $fontSize = [math]::Max(6, [math]::Floor($size * 0.45))
  $font = New-Object System.Drawing.Font("Arial", $fontSize, [System.Drawing.FontStyle]::Bold)
  $sf = New-Object System.Drawing.StringFormat
  $sf.Alignment = "Center"
  $sf.LineAlignment = "Center"
  $rect = New-Object System.Drawing.RectangleF(0, 0, $size, $size)
  $g.DrawString("R", $font, [System.Drawing.Brushes]::White, $rect, $sf)
  $path = Join-Path $dir ("icon" + $size + ".png")
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose()
  $bmp.Dispose()
}

Write-Host "Icons created in $dir"
