# Numbers

<!-- count -->
Fastest in 34 of 56 tests, tied in 5, behind in 17.
<!-- /count -->

Medians in milliseconds. Bold is the fastest. Brackets mean that the program found something else than GNU, so it doesn't count. "Tied" is less than 5% apart. The count takes both sets of tests together.

## First set

A Linux source tree (7.4: 97,000 files, 1.8 GB), 24,000 made-up files, and a made-up log of 1.1 GB, on 16 cores.

<!-- first -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.30** | 0.69 | 0.67 | 1.47 | 0.89 | 2.01 | (2.68) | 0.41 | 2.71 | 2.55 |  | 1.4x faster, krep |
| Two words in an 80 KB file | **0.39** | 0.85 | 0.85 | 1.52 | 1.11 | 2.06 | (3.04) | 0.56 | 4.10 | 2.80 |  | 1.4x faster, krep |
| Search what comes through a pipe | **0.42** | 0.70 | 0.68 | 1.40 | 0.85 | 1.91 | 1.70 | 0.47 | 2.48 |  |  | 1.1x faster, krep |
| Search a folder of 40 files | **0.42** | 0.77 | 0.80 | 3.51 | 1.54 | 3.36 | 2.84 | 1.11 | 2.41 | 2.55 | 1.31 | 1.8x faster, GNU |
| Search thousands of small files | **8.82** | 68.3 | 69.5 | 34.7 | 32.9 | 43.2 | 262 | 41.2 | 34.3 | 147 | 160 | 3.7x faster, bgrep |
| A pattern without any fixed text in them | **9.26** | 127 | 127 | 33.2 | 26.1 | 42.7 | 267 | 51.7 | 63.9 | 149 | 344 | 2.8x faster, bgrep |
| A rare name in a whole source tree | **56.3** | 1,091 | 1,169 | 127 | 95.2 | 169 | 1,211 | 274 | 194 | 752 | 1,291 | 1.7x faster, bgrep |
| The same in one folder, not read since the start | **59.0** | 481 | 502 | 83.5 | 67.3 | 76.9 | 170 | 175 | 107 | 103 | 492 | 1.1x faster, bgrep |
| A rare name in the tree, on one core | 420 | 1,063 | 1,121 | 525 | **389** | 663 | 1,254 | 557 | 1,214 | 1,267 | 1,155 | 1.1x slower, bgrep |
| Either of two names in the tree | **55.2** | 2,415 | 2,552 | 130 | 107 | 174 | 1,261 | 2,995 | 5,063 | 703 | 2,869 | 1.9x faster, bgrep |
| The same, upper or lower case | **61.6** | 2,982 | 3,173 | 126 | 105 | 166 | 1,216 | 5,673 | 5,168 | 1,346 | 10,864 | 1.7x faster, bgrep |
| A common word in the tree | **100** | 1,690 | 1,683 | 192 | 116 | 305 | 2,639 | 998 | 5,122 | 995 | 2,508 | 1.2x faster, bgrep |
| A pattern without any fixed text in the tree | **93.6** | 3,947 | 4,038 | 261 | 110 | 190 | 1,332 | 7,133 | 3,230 | 3,153 | 22,868 | 1.2x faster, bgrep |
| A word with an umlaut in the tree | **49.4** | 1,138 | 1,154 | 158 | 152 | 196 | 1,226 | 258 | 161 | 667 | 891 | 3.1x faster, bgrep |
| A pattern for words with an umlaut | **62.2** | 1,400 | 1,443 | 202 | 139 | (433) | (1,160) | (1,232) | (2,214) | 1,125 | 20,883 | 2.2x faster, bgrep |
| Only in header files | **25.8** | 306 | 303 | 51.5 | 49.2 | 87.7 | 318 | 122 | 106 | 262 | 599 | 1.9x faster, bgrep |
| Search a large log | **20.0** | 706 | 696 | 106 | 37.2 | 136 | (1,455) | 219 | 570 | 822 |  | 1.9x faster, bgrep |
| A common word in a large log | **28.6** | 749 | 768 | 157 | 92.9 | 151 | (1,815) | 259 | 1,430 | 933 |  | 3.2x faster, bgrep |
| Either of two words in a large log | **23.6** | 1,727 | 1,769 | 143 | 59.9 | 171 | (1,983) | 2,414 | 26,551 | 12,684 |  | 2.5x faster, bgrep |
| Only the matching parts, from a large log | **24.7** | 972 | 1,024 | 160 | 125 | 182 | 2,300 | (2,944) | (1,397) | 10,241 |  | 5.1x faster, bgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.1 | 2.5 | 2.5 | 4.0 | 5.1 | 6.3 | 3.8 | 1.9 | 8.5 | 5.1 |  |
| Two words in an 80 KB file | 1.5 | 2.6 | 2.6 | 4.1 | 5.9 | 6.7 | 3.9 | 2.0 | 8.8 | 4.5 |  |
| Search what comes through a pipe | 1.1 | 2.4 | 2.3 | 4.2 | 5.2 | 6.3 | 4.0 | 1.6 | 8.5 |  |  |
| Search a folder of 40 files | 1.4 | 2.4 | 2.4 | 5.9 | 5.7 | 6.8 | 3.9 | 2.0 | 7.2 | 4.8 | 5.4 |
| Search thousands of small files | 7.1 | 2.6 | 2.5 | 8.3 | 7.7 | 8.1 | 4.0 | 2.0 | 21 | 5.9 | 8.0 |
| A pattern without any fixed text in them | 9.5 | 2.4 | 2.5 | 8.2 | 8.1 | 8.1 | 4.4 | 2.1 | 20 | 5.6 | 8.0 |
| A rare name in a whole source tree | 38 | 3.5 | 3.3 | 13 | 15 | 15 | 55 | 72 | 30 | 137 | 31 |
| The same in one folder, not read since the start | 11 | 2.5 | 2.5 | 6.8 | 11 | 8.9 | 3.9 | 3.1 | 21 | 9.9 | 7.0 |
| A rare name in the tree, on one core | 39 | 3.5 | 3.2 | 13 | 15 | 6.5 | 55 | 67 | 34 | 135 | 31 |
| Either of two names in the tree | 38 | 3.6 | 3.4 | 14 | 15 | 16 | 64 | 106 | 25 | 151 | 31 |
| The same, upper or lower case | 35 | 3.7 | 3.5 | 14 | 15 | 16 | 70 | 106 | 29 | 151 | 31 |
| A common word in the tree | 126 | 3.5 | 3.3 | 15 | 19 | 17 | 61 | 66 | 25 | 147 | 309 |
| A pattern without any fixed text in the tree | 39 | 3.6 | 3.3 | 14 | 15 | 17 | 68 | 99 | 24 | 159 | 31 |
| A word with an umlaut in the tree | 37 | 3.6 | 3.3 | 13 | 15 | 16 | 61 | 68 | 26 | 138 | 31 |
| A pattern for words with an umlaut | 48 | 3.6 | 3.4 | 14 | 15 | 29 | 67 | 104 | 25 | 161 | 31 |
| Only in header files | 37 | 3.1 | 3.0 | 10 | 14 | 10.0 | 56 | 63 | 24 | 135 | 31 |
| Search a large log | 17 | 2.6 | 2.7 | 1076 | 6.7 | 6.3 | 1074 | 1074 | 8.4 | 1077 |  |
| A common word in a large log | 35 | 2.4 | 2.7 | 1076 | 7.0 | 6.3 | 1077 | 1076 | 11 | 1092 |  |
| Either of two words in a large log | 19 | 2.6 | 2.7 | 1076 | 7.1 | 6.7 | 1075 | 1074 | 8.3 | 1076 |  |
| Only the matching parts, from a large log | 21 | 2.4 | 2.7 | 1076 | 7.4 | 6.4 | 1076 | 1074 | 13 | 1078 |  |
| the program on disk | 1.9 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.35** | 1.03 | 1.06 | 2.10 | 0.94 | 3.80 | 0.89 | 3.07 | 2.5x faster, bfd |
| Find among thousands of files | 3.92 | 10.5 | 10.6 | 9.44 | 19.1 | 7.60 | **3.10** | 4.34 | 1.3x slower, bfd |
| Find files by name in a source tree | 10.2 | 74.1 | 74.1 | 42.3 | 123 | 22.0 | **9.78** | 10.6 | the same, bfd |
| The same in one folder, not read since the start | **12.5** | 28.5 | 26.3 | 21.0 | 30.0 | 23.1 | 18.2 | 29.5 | 1.5x faster, bfd |
| Find by name on one core | 48.4 | 84.7 | 78.3 | 66.0 | 176 | 84.2 | **40.9** | 50.0 | 1.2x slower, bfd |
| List every file of the tree | 12.6 | 60.2 | 60.7 | 26.6 | 152 | 21.2 | **10.6** | 11.7 | 1.2x slower, bfd |
| Find large files | **23.2** | 149 | 149 | 52.4 | 169 |  |  |  | 2.3x faster, bfs |
| List folders two levels deep | **0.77** | 2.26 | 2.10 | 2.11 | 3.49 | 5.37 | 1.60 | 2.84 | 2.1x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.5 | 2.7 | 3.2 | 3.4 | 3.5 | 5.3 | 3.9 | 17 |
| Find among thousands of files | 1.9 | 2.8 | 3.3 | 4.1 | 3.4 | 9.7 | 5.7 | 29 |
| Find files by name in a source tree | 8.5 | 3.1 | 3.5 | 8.3 | 3.7 | 16 | 6.5 | 35 |
| The same in one folder, not read since the start | 1.4 | 2.7 | 3.3 | 3.3 | 3.4 | 7.6 | 4.8 | 27 |
| Find by name on one core | 8.8 | 3.1 | 3.4 | 8.3 | 3.7 | 16 | 6.7 | 35 |
| List every file of the tree | 12 | 2.9 | 3.3 | 8.3 | 3.4 | 20 | 7.1 | 31 |
| Find large files | 6.4 | 2.9 | 3.4 | 19 | 4.1 |  |  |  |
| List folders two levels deep | 0.7 | 2.6 | 3.1 | 3.4 | 3.3 | 6.8 | 4.6 | 24 |
| the program on disk | 0.6 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /first -->

## Second set

The Node.js source tree and other made-up files, on 4 cores. It isn't looked at while making brep faster, so it shows whether a gain is real.

<!-- second -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.31** | 0.72 | 0.68 | 1.45 | 0.85 | 2.07 | (2.41) | 0.41 | 1.69 | 1.79 |  | 1.3x faster, krep |
| Two words in an 80 KB file | **0.41** | 1.07 | 1.06 | 1.45 | 1.08 | 2.02 | (2.70) | 0.85 | 6.30 | 3.76 |  | 2.1x faster, krep |
| Search what comes through a pipe | **0.42** | 0.73 | 0.74 | 1.25 | 0.75 | 1.74 | 1.72 | 0.52 | 1.44 |  |  | 1.2x faster, krep |
| Search a folder of 40 files | **0.65** | 1.30 | 1.32 | 3.20 | 1.71 | 4.59 | 4.13 | 1.62 | 2.21 | 3.40 | 2.00 | 2.0x faster, GNU |
| Search thousands of small files | 9.27 | 39.7 | 39.7 | 13.6 | **8.70** | 16.7 | 90.8 | 19.7 | 28.6 | 36.6 | 62.1 | 1.1x slower, bgrep |
| A pattern without any fixed text in them | 11.8 | 95.0 | 92.8 | 15.5 | **10.3** | 18.5 | 92.5 | 33.7 | 106 | 33.7 | 126 | 1.1x slower, bgrep |
| A rare name in a whole source tree | 79.8 | 504 | 494 | 97.2 | **74.4** | 106 | 622 | 199 | 207 | 327 | 674 | 1.1x slower, bgrep |
| The same in one folder, not read since the start | 262 | 893 | 870 | 222 | 188 | **95.2** | 166 | 148 | 191 | 116 | 774 | 2.7x slower, ugrep |
| A rare name in the tree, on one core | 269 | 541 | 555 | 347 | **254** | 382 | 710 | 295 | 513 | 572 | 700 | 1.1x slower, bgrep |
| Either of two names in the tree | 88.9 | 903 | 911 | 111 | **85.6** | 118 | 735 | 850 | 5,661 | 471 | 1,678 | the same, bgrep |
| The same, upper or lower case | 89.7 | 990 | 1,025 | 113 | **88.2** | 106 | 728 | 1,776 | 6,363 | 1,829 | 6,503 | the same, bgrep |
| A common word in the tree | **133** | 933 | 1,007 | (236) | (121) | (246) | (2,003) | 496 | (2,488) | (518) | (1,655) | 3.7x faster, krep |
| A pattern without any fixed text in the tree | 145 | 1,200 | 1,183 | 233 | **110** | 175 | 720 | 1,824 | 3,896 | 3,033 | 9,510 | 1.3x slower, bgrep |
| A word with an umlaut in the tree | 82.7 | 766 | 779 | 101 | **77.9** | 113 | 691 | 197 | 248 | 320 | 654 | 1.1x slower, bgrep |
| A pattern for words with an umlaut | 110 | 1,149 | 1,130 | 125 | **95.8** | 147 | (770) | (999) | (3,361) | 1,825 | (14,166) | 1.1x slower, bgrep |
| Only in header files | 21.0 | 101 | 101 | 27.6 | **17.2** | 43.2 | 83.8 | 54.5 | 66.3 | 60.4 | 300 | 1.2x slower, bgrep |
| Search a large log | **13.2** | 232 | 237 | 34.6 | 13.6 | 46.1 | (490) | 89.2 | 188 | 265 |  | the same, bgrep |
| A common word in a large log | **18.3** | 245 | 246 | 52.8 | 31.4 | 48.0 | (598) | 90.4 | 418 | 317 |  | 1.7x faster, bgrep |
| Either of two words in a large log | 22.3 | 556 | 574 | 49.6 | **21.6** | 58.5 | (667) | 843 | 8,718 | 4,104 |  | the same, bgrep |
| Only the matching parts, from a large log | **18.7** | 315 | 318 | 52.3 | 44.0 | 62.3 | 735 | (836) | (423) | 3,190 |  | 2.3x faster, bgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.0 | 2.5 | 2.5 | 4.0 | 5.1 | 6.3 | 3.9 | 1.8 | 5.2 | 4.9 |  |
| Two words in an 80 KB file | 1.7 | 2.6 | 2.6 | 4.3 | 5.9 | 6.6 | 3.8 | 2.1 | 5.7 | 4.7 |  |
| Search what comes through a pipe | 1.3 | 2.5 | 2.5 | 4.1 | 5.3 | 6.3 | 3.7 | 1.8 | 5.7 |  |  |
| Search a folder of 40 files | 1.2 | 2.4 | 2.4 | 4.9 | 5.7 | 6.8 | 3.9 | 2.0 | 5.9 | 5.2 | 5.4 |
| Search thousands of small files | 3.3 | 2.6 | 2.6 | 5.0 | 6.1 | 7.1 | 4.0 | 2.0 | 13 | 5.7 | 6.2 |
| A pattern without any fixed text in them | 4.2 | 2.5 | 2.4 | 5.0 | 6.8 | 7.2 | 3.9 | 2.1 | 11 | 5.0 | 6.2 |
| A rare name in a whole source tree | 22 | 12 | 10 | 25 | 19 | 32 | 22 | 26 | 17 | 94 | 30 |
| The same in one folder, not read since the start | 7.0 | 2.5 | 2.7 | 5.6 | 7.3 | 9.9 | 3.9 | 4.1 | 14 | 11 | 7.4 |
| A rare name in the tree, on one core | 19 | 12 | 10 | 25 | 18 | 14 | 21 | 26 | 16 | 91 | 30 |
| Either of two names in the tree | 21 | 12 | 10 | 24 | 18 | 33 | 30 | 49 | 12 | 95 | 30 |
| The same, upper or lower case | 17 | 13 | 10 | 26 | 20 | 33 | 30 | 47 | 13 | 95 | 30 |
| A common word in the tree | 99 | 12 | 10 | 39 | 26 | 36 | 32 | 27 | 42 | 121 | 225 |
| A pattern without any fixed text in the tree | 20 | 12 | 10 | 27 | 21 | 30 | 32 | 55 | 12 | 93 | 30 |
| A word with an umlaut in the tree | 17 | 12 | 10 | 26 | 19 | 33 | 22 | 26 | 15 | 94 | 30 |
| A pattern for words with an umlaut | 23 | 13 | 10 | 27 | 20 | 39 | 32 | 61 | 12 | 95 | 31 |
| Only in header files | 9.4 | 4.1 | 4.0 | 6.5 | 8.9 | 9.6 | 14 | 14 | 15 | 30 | 22 |
| Search a large log | 6.6 | 2.6 | 2.7 | 361 | 6.6 | 6.3 | 360 | 359 | 5.7 | 362 |  |
| A common word in a large log | 9.0 | 2.5 | 2.7 | 361 | 363 | 6.2 | 361 | 360 | 11 | 367 |  |
| Either of two words in a large log | 7.2 | 2.6 | 2.6 | 361 | 7.2 | 6.7 | 360 | 359 | 5.7 | 362 |  |
| Only the matching parts, from a large log | 6.3 | 2.4 | 2.7 | 361 | 7.5 | 6.4 | 361 | 360 | 10 | 362 |  |
| the program on disk | 1.9 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.23** | 0.68 | 0.70 | 1.22 | 0.65 | 2.31 | 0.61 | 1.77 | 2.7x faster, bfd |
| Find among thousands of files | 2.38 | 4.66 | 4.78 | 4.27 | 6.35 | 5.67 | **2.10** | 2.84 | 1.1x slower, bfd |
| Find files by name in a source tree | 12.6 | 48.3 | 48.1 | 20.1 | 74.7 | 26.9 | **9.86** | 12.2 | 1.3x slower, bfd |
| The same in one folder, not read since the start | **17.1** | 38.6 | 41.8 | 27.2 | 38.8 | 28.7 | 24.0 | 29.1 | 1.4x faster, bfd |
| Find by name on one core | 30.5 | 53.5 | 49.5 | 40.8 | 102 | 52.7 | **26.5** | 31.5 | 1.1x slower, bfd |
| List every file of the tree | 13.6 | 42.0 | 42.1 | 17.2 | 99.4 | 28.3 | **11.3** | 12.8 | 1.2x slower, bfd |
| Find large files | **28.5** | 92.5 | 91.9 | 40.2 | 102 |  |  |  | 1.4x faster, bfs |
| List folders two levels deep | **0.46** | 1.23 | 1.26 | 1.56 | 1.62 | 3.12 | 0.98 | 1.87 | 2.1x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.5 | 2.7 | 3.0 | 3.4 | 3.5 | 3.9 | 3.9 | 14 |
| Find among thousands of files | 1.5 | 2.8 | 3.2 | 4.4 | 3.5 | 5.3 | 4.6 | 14 |
| Find files by name in a source tree | 7.7 | 4.4 | 4.7 | 8.5 | 3.7 | 12 | 4.6 | 16 |
| The same in one folder, not read since the start | 1.8 | 2.7 | 3.2 | 3.8 | 3.5 | 4.7 | 4.5 | 16 |
| Find by name on one core | 7.4 | 4.4 | 4.8 | 8.3 | 3.7 | 12 | 4.5 | 17 |
| List every file of the tree | 9.7 | 4.0 | 4.6 | 8.3 | 3.5 | 12 | 4.8 | 16 |
| Find large files | 5.4 | 4.2 | 4.7 | 15 | 4.0 |  |  |  |
| List folders two levels deep | 0.7 | 2.7 | 3.1 | 3.3 | 3.3 | 4.6 | 4.0 | 14 |
| the program on disk | 0.6 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /second -->

## How it was measured

On December 23, 2026, on a virtual machine with 16 cores of an AMD EPYC and 32 GB, shared with others, Ubuntu 24.04. All programs took turns in each test, and their output was read through a pipe. Each test ran 5 to 200 times. A program more than 10 times slower than the fastest, and above half a second, ran only twice. "Cold" tests emptied the system's file cache before each run.

brep was commit c566c40, built with Blood 0.0.19. With 0.0.20, five tests in turns gave the same times.

Against: GNU grep 3.11 and findutils 4.9 as the system ships them, the newest GNU grep 3.12 and findutils 4.11, ripgrep 16.0.0, ugrep 7.8.5, bgrep 0.1.9 and bfd 0.1.5 from Blood, The Silver Searcher (ag) 2.2.0, krep 4.0.0, sift of June 2026, `git grep --no-index` 2.43, fastripgrep (frg) 0.3.0 without its index, fd 10.5.2, bfs 4.1.7, fdf 0.9.8 and uutils' find 0.11.0. Each was told to search everything, hidden and ignored files too, as grep and find do. Left out: tools that need an index first, such as zoekt, and hypergrep, which didn't build.

What to know when reading them:

- Tests with many threads are noisy. The same program can take twice as long a minute later, so differences below 10% may turn around in the next run.
- An empty field means that the program can't do that test in this form.
- brep pays for its speed in large trees with memory: finished output waits for its turn. With very many matches that was 126 MB, where bgrep took 19 and GNU grep 4.
- The size on disk doesn't include shared libraries. brep, ripgrep and fd need none.

[`test/opponents.sh`](../test/opponents.sh) fetches the others, and this measures it all again and draws the picture:

```sh
export OPP=~/opp/bin TREES=~/trees BIN=$PWD/dist/linux-x86_64
test/climb.py /tmp/first && SECOND=1 test/climb.py /tmp/second && docs/draw.py /tmp/first.json /tmp/second.json
```
