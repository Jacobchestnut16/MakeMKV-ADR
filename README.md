# MakeMKV-ADR
MakeMKV (A)utomatic (D)isk (R)ipping Based on (A)utomatic (R)ipping (M)achine  

This project works as a standalone project or soon to be joined with my other repo jelly-stat

The purpose of this project is to make a collectors life easier. ARM has outdated itself and sometimes
doesn't work to its fullest potential; therefore I decided to create this project to create a better ARM -> ADR.

Docker is not supported yet, to run this copy the project to your desktop and use python to run `python3 main.py`
this runs on the default 5000 port, .env is not set up fully to support different ports.

This has only been tested on a windows machine, but does has the correct code to support linux and most unix based OS's.
But do be advised windows names drives by single letter so if you have multiple drives and are using a non windows device
it might see them as one drive at a time.