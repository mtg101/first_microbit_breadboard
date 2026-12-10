@echo off
rem Flash with our own script and MicroPython v2.1.2, not uflash (which only puts a 2021 beta on).
rem The old line, to undo: py -m uflash %*
py C:\bin\microbit_flash.py %*
