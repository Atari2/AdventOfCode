param(
    [Int32]$year = (Get-Date).Year
)

if ($IsWindows) {
    $compiler = "cl"
    $python = "py"
} else {
    $compiler = "g++"
    $python = "python3"
}

if (-not (Test-Path $year)) {
    Write-Host "Directory $year does not exist"
    exit 1
}

if (Get-Command $python -ErrorAction SilentlyContinue) {
    $version = [System.Version](& $python --version).Split(" ")[1]
    if ($version -le [System.Version]"3.11") {
        Write-Host "Python version $version is not supported, please install Python 3.11 or above"
        exit 1
    }
    & $python -c "import numpy;import scipy" | Out-Null     # check for numpy and scipy
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Numpy and Scipy found"
    }
    else {
        Write-Host "Numpy and/or Scipy not found, please install numpy and scipy for Python"
        exit 1
    }
    Write-Host "Python version $version found"
}
else {
    Write-Host "Python not found, please install Python 3.11 or above"
    exit 1
}

if (Get-Command $compiler -ErrorAction SilentlyContinue) {
    Write-Host "MSVC/gcc compiler already available"
} elseif ($IsWindows) {
    if (-not (Test-Path "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe")) {
        Write-Host "Visual Studio not found, please install Visual Studio 2022 Preview with the C++ workload"
        exit 1
    }
    $vsPath = &"${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -prerelease -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationpath
    $commonLocation = "$vsPath\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"
    if (Test-Path $commonLocation) {
        $dllPath = $commonLocation
    } else {
        $dllPath = (Get-ChildItem $vsPath -Recurse -File -Filter Microsoft.VisualStudio.DevShell.dll).FullName
    }
    Import-Module -Force $dllPath
    Enter-VsDevShell -VsInstallPath $vsPath -SkipAutomaticLocation -DevCmdArguments '-arch=x64'
}

Push-Location $year
Get-Content EXPECTED.lst | ForEach-Object {
    $dir, $exp_part1, $exp_part2 = $_.Split(" ")
    
    Push-Location $dir
    if (Test-Path main.py -PathType Leaf) {
        $part1, $part2 = (& $python main.py).Split(" ")
        if ($part1 -eq $exp_part1 -and $part2 -eq $exp_part2) {
            Write-Host "Python OK: $dir"
        }
        else {
            Write-Host "Python FAIL: $dir"
            Write-Host "Expected: $exp_part1 $exp_part2 but got $part1 $part2"
        }
    }
    if (Test-Path main.c -PathType Leaf) {
        # only test the C version if it exists
        Remove-Item -ErrorAction SilentlyContinue .\main.exe
        if ($IsWindows) {
            cl /nologo /O2 main.c | Out-Null
            $part1, $part2 = (.\main.exe).Split(" ")
        } else {
            gcc -std=c++23 -O2 main.c  | Out-Null
            $part1, $part2 = (.\a.out).Split(" ")
        }
        if ($part1 -eq $exp_part1 -and $part2 -eq $exp_part2) {
            Write-Host "C OK: $dir"
        }
        else {
            Write-Host "C FAIL: $dir"
            Write-Host "Expected: $exp_part1 $exp_part2 but got $part1 $part2"
        }
    }
    if (Test-Path main.cpp -PathType Leaf) {
        Remove-Item -ErrorAction SilentlyContinue .\main.exe
        if ($IsWindows) {
            cl /nologo /O2 /EHsc /std:c++latest main.cpp | Out-Null
            $part1, $part2 = (.\main.exe).Split(" ")
        } else {
            g++ -O2 -std=c++23 main.cpp | Out-Null
            $part1, $part2 = (.\a.out).Split(" ")
        }
        if ($part1 -eq $exp_part1 -and $part2 -eq $exp_part2) {
            Write-Host "CPP OK: $dir"
        }
        else {
            Write-Host "CPP FAIL: $dir"
            Write-Host "Expected: $exp_part1 $exp_part2 but got $part1 $part2"
        }
    }
    Pop-Location
}

Pop-Location