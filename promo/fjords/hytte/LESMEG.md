Versjon 2 (24.12.2026): synlig peis med levende flammer, ny nisse/troll/ryttere. Versjon 1 ligger i gammel/ og enheter/.
Hel film (1 time, 1,47 GB) settes sammen på sekunder:
  sed "s#/tmp/cab3/u/#<mappe>/enheter-v2/#" l.txt > l2.txt && ffmpeg -f concat -safe 0 -i l2.txt -i a.m4a -map 0:v -map 1:a -c copy -t 3600 -movflags +faststart film.mp4
Hendelser: nisse 4:05, lykt 11:23, troll 16:44, øyne 24:46, trekk 30:49, Åsgårdsreien 37:24, lampen tennes 44:08, nisse 51:25, «god natt» 59:23.
Shorts: cabin-short-troll.mp4, cabin-short-nisse.mp4. Ikke publisert; venter på Teds ja.
kilde/v2: prep.py (bakgrunn uten flammer) -> mkfire.py (flammesløyfe) -> cab3.py (16 biter à 40 s) -> finish.sh.
