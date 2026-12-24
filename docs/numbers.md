# Numbers

<!-- count -->
Fastest in 47 of 56 tests, tied in 6, behind in 3.
<!-- /count -->

Medians in milliseconds. Bold is the fastest. Brackets mean that the program found something else than GNU, so it doesn't count. "Tied" is less than 5% apart. The count takes both sets of tests together.

## First set

A Linux source tree (7.4: 97,000 files, 1.8 GB), 24,000 made-up files, and a made-up log of 1.1 GB, on 16 cores.

<!-- first -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.61** | 1.44 | 1.36 | 2.03 | 1.47 | 3.47 | (4.80) | 0.90 | 4.75 | 4.07 |  | 1.5x faster, krep |
| Two words in an 80 KB file | **0.78** | 1.79 | 1.70 | 2.33 | 1.87 | 3.73 | (5.45) | 1.20 | 7.67 | 5.63 |  | 1.5x faster, krep |
| Search what comes through a pipe | **1.08** | 1.75 | 1.66 | 2.39 | 1.83 | 3.95 | 4.51 | 1.28 | 6.69 |  |  | 1.2x faster, krep |
| Search a folder of 40 files | **0.98** | 1.88 | 1.69 | 6.06 | 4.31 | 6.52 | 6.82 | 2.55 | 5.55 | 5.59 | 2.49 | 1.7x faster, GNU, newest |
| Search thousands of small files | **11.5** | 99.9 | 98.0 | 47.0 | 34.0 | 56.7 | 346 | 63.0 | 59.4 | 232 | 231 | 3.0x faster, bgrep |
| A pattern without any fixed text in them | **13.7** | 163 | 167 | 50.5 | 33.1 | 61.9 | 351 | 116 | 142 | 259 | 499 | 2.4x faster, bgrep |
| A rare name in a whole source tree | **71.5** | 1,302 | 1,183 | 198 | 141 | 244 | 1,456 | 622 | 407 | 1,157 | 1,446 | 2.0x faster, bgrep |
| The same in one folder, not read since the start | **85.6** | 828 | 790 | 142 | 105 | 125 | 257 | 219 | 148 | 229 | 859 | 1.2x faster, bgrep |
| A rare name in the tree, on one core | 500 | 1,292 | 1,270 | 707 | **491** | 855 | 1,497 | 740 | 1,697 | 1,233 | 1,626 | the same, bgrep |
| Either of two names in the tree | **88.7** | 3,148 | 2,893 | 216 | 154 | 276 | 1,719 | 4,302 | 8,088 | 1,646 | 4,203 | 1.7x faster, bgrep |
| The same, upper or lower case | **93.4** | 3,671 | 3,852 | 270 | 170 | 315 | 2,519 | 9,002 | 10,733 | 5,645 | 24,463 | 1.8x faster, bgrep |
| A common word in the tree | **117** | 2,017 | 1,969 | 322 | 176 | 436 | 3,835 | 1,537 | 6,021 | 1,496 | 3,274 | 1.5x faster, bgrep |
| A pattern without any fixed text in the tree | **108** | 4,996 | 5,057 | 340 | 177 | 282 | 2,229 | 10,361 | 5,878 | 4,991 | 32,819 | 1.6x faster, bgrep |
| A word with an umlaut in the tree | **58.1** | 1,520 | 1,455 | 184 | 136 | 223 | 1,409 | 518 | 325 | 1,233 | 1,219 | 2.3x faster, bgrep |
| A pattern for words with an umlaut | **92.3** | 1,825 | 1,748 | 207 | 152 | (653) | (1,715) | (1,979) | (3,460) | 1,785 | 32,616 | 1.6x faster, bgrep |
| Only in header files | **36.1** | 386 | 388 | 80.1 | 67.0 | 129 | 433 | 221 | 162 | 464 | 932 | 1.9x faster, bgrep |
| Search a large log | **15.2** | 762 | 774 | 110 | 38.2 | 157 | (1,458) | 255 | 631 | 930 |  | 2.5x faster, bgrep |
| A common word in a large log | **26.6** | 780 | 816 | 174 | 101 | 152 | (1,783) | 274 | 1,627 | 1,046 |  | 3.8x faster, bgrep |
| Either of two words in a large log | **20.0** | 1,925 | 2,014 | 173 | 77.0 | 191 | (2,276) | 2,831 | 38,270 | 16,971 |  | 3.8x faster, bgrep |
| Only the matching parts, from a large log | **36.6** | 1,135 | 1,159 | 213 | 217 | 243 | 2,555 | (3,210) | (2,026) | 15,518 |  | 5.8x faster, ripgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.5 | 2.5 | 2.4 | 4.3 | 5.6 | 6.2 | 3.9 | 1.9 | 9.4 | 4.9 |  |
| Two words in an 80 KB file | 2.1 | 2.6 | 2.5 | 4.4 | 6.0 | 6.7 | 3.9 | 2.0 | 8.9 | 4.5 |  |
| Search what comes through a pipe | 1.6 | 2.3 | 2.3 | 4.3 | 5.5 | 6.2 | 3.9 | 1.6 | 9.5 |  |  |
| Search a folder of 40 files | 2.5 | 2.4 | 2.5 | 6.2 | 6.0 | 6.7 | 3.8 | 2.1 | 8.8 | 5.0 | 5.8 |
| Search thousands of small files | 6.4 | 2.6 | 2.5 | 8.3 | 7.7 | 7.9 | 4.0 | 2.0 | 28 | 6.1 | 8.4 |
| A pattern without any fixed text in them | 7.1 | 2.4 | 2.4 | 8.4 | 8.3 | 7.6 | 4.5 | 2.1 | 24 | 5.7 | 8.3 |
| A rare name in a whole source tree | 36 | 3.5 | 3.3 | 14 | 16 | 15 | 61 | 66 | 33 | 138 | 31 |
| The same in one folder, not read since the start | 8.4 | 2.5 | 2.5 | 7.1 | 9.6 | 9.1 | 4.0 | 3.2 | 20 | 9.6 | 7.3 |
| A rare name in the tree, on one core | 36 | 3.5 | 3.3 | 14 | 16 | 6.5 | 60 | 66 | 36 | 130 | 31 |
| Either of two names in the tree | 35 | 3.6 | 3.4 | 13 | 16 | 15 | 65 | 105 | 24 | 147 | 31 |
| The same, upper or lower case | 37 | 3.7 | 3.5 | 13 | 19 | 11 | 62 | 98 | 29 | 149 | 31 |
| A common word in the tree | 131 | 3.5 | 3.3 | 15 | 19 | 18 | 56 | 69 | 27 | 145 | 309 |
| A pattern without any fixed text in the tree | 36 | 3.6 | 3.3 | 13 | 16 | 16 | 67 | 101 | 26 | 155 | 31 |
| A word with an umlaut in the tree | 35 | 3.5 | 3.3 | 14 | 16 | 14 | 73 | 72 | 35 | 140 | 31 |
| A pattern for words with an umlaut | 49 | 3.6 | 3.4 | 14 | 17 | 29 | 63 | 106 | 26 | 159 | 31 |
| Only in header files | 34 | 3.1 | 3.0 | 10 | 15 | 10.0 | 58 | 59 | 30 | 134 | 31 |
| Search a large log | 16 | 2.6 | 2.6 | 1076 | 6.8 | 6.2 | 1074 | 1074 | 8.9 | 1077 |  |
| A common word in a large log | 40 | 2.4 | 2.5 | 1076 | 7.1 | 6.2 | 1077 | 1076 | 11 | 1092 |  |
| Either of two words in a large log | 18 | 2.6 | 2.7 | 1076 | 7.4 | 6.6 | 1075 | 1074 | 8.4 | 1076 |  |
| Only the matching parts, from a large log | 21 | 2.4 | 2.7 | 1076 | 7.4 | 6.4 | 1076 | 1074 | 11 | 1078 |  |
| the program on disk | 2.1 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.71** | 1.79 | 1.76 | 4.74 | 1.58 | 9.62 | 1.69 | 8.64 | 2.2x faster, uutils |
| Find among thousands of files | **4.60** | 15.3 | 16.4 | 14.8 | 24.4 | 16.5 | 6.85 | 10.4 | 1.5x faster, bfd |
| Find files by name in a source tree | **11.5** | 94.6 | 99.0 | 51.5 | 147 | 38.3 | 15.7 | 17.6 | 1.4x faster, bfd |
| The same in one folder, not read since the start | **13.7** | 36.1 | 37.6 | 39.6 | 38.9 | 62.2 | 23.9 | 39.8 | 1.7x faster, bfd |
| Find by name on one core | 50.2 | 96.0 | 92.6 | 86.2 | 210 | 97.4 | **45.8** | 54.1 | 1.1x slower, bfd |
| List every file of the tree | **15.5** | 82.9 | 81.7 | 52.0 | 177 | 57.0 | 20.1 | 24.7 | 1.3x faster, bfd |
| Find large files | **22.9** | 169 | 181 | 105 | 210 |  |  |  | 4.6x faster, bfs |
| List folders two levels deep | 3.72 | 3.88 | 3.87 | 5.41 | 5.77 | 9.08 | **3.51** | 7.05 | 1.1x slower, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.7 | 2.7 | 3.1 | 3.4 | 3.5 | 5.3 | 3.9 | 16 |
| Find among thousands of files | 2.0 | 2.8 | 3.2 | 4.4 | 3.3 | 8.5 | 5.6 | 25 |
| Find files by name in a source tree | 7.8 | 3.1 | 3.5 | 8.1 | 3.7 | 20 | 6.8 | 35 |
| The same in one folder, not read since the start | 1.9 | 2.8 | 3.3 | 3.5 | 3.5 | 7.6 | 4.6 | 25 |
| Find by name on one core | 8.1 | 3.1 | 3.4 | 8.3 | 3.7 | 20 | 6.8 | 35 |
| List every file of the tree | 12 | 2.9 | 3.4 | 8.3 | 3.5 | 21 | 6.6 | 30 |
| Find large files | 5.8 | 3.0 | 3.4 | 19 | 4.1 |  |  |  |
| List folders two levels deep | 0.9 | 2.6 | 3.1 | 3.3 | 3.3 | 6.9 | 4.4 | 24 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /first -->

## Second set

The Node.js source tree and other made-up files, on 4 cores. It isn't looked at while making brep faster, so it shows whether a gain is real.

<!-- second -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.68** | 1.42 | 1.25 | 2.42 | 1.68 | 3.56 | (5.27) | 0.89 | 3.09 | 3.45 |  | 1.3x faster, krep |
| Two words in an 80 KB file | **0.85** | 1.85 | 1.78 | 2.37 | 1.89 | 3.29 | (4.76) | 1.35 | 9.57 | 6.27 |  | 1.6x faster, krep |
| Search what comes through a pipe | **0.72** | 1.15 | 1.17 | 2.17 | 1.40 | 2.94 | 3.14 | 0.85 | 2.51 |  |  | 1.2x faster, krep |
| Search a folder of 40 files | 2.07 | 2.00 | 1.95 | 4.09 | 2.74 | 4.95 | 6.16 | **1.77** | 3.20 | 3.22 | 2.98 | 1.2x slower, krep |
| Search thousands of small files | **11.3** | 50.0 | 47.9 | 18.3 | 12.0 | 22.4 | 113 | 24.2 | 38.6 | 44.7 | 80.2 | 1.1x faster, bgrep |
| A pattern without any fixed text in them | **12.7** | 111 | 109 | 20.8 | 15.0 | 24.9 | 123 | 45.0 | 164 | 44.7 | 175 | 1.2x faster, bgrep |
| A rare name in a whole source tree | **84.8** | 588 | 597 | 124 | 93.0 | 143 | 865 | 269 | 265 | 465 | 820 | 1.1x faster, bgrep |
| The same in one folder, not read since the start | **116** | 1,018 | 920 | 244 | 235 | 143 | 220 | 184 | 258 | 196 | 1,061 | 1.2x faster, ugrep |
| A rare name in the tree, on one core | **298** | 602 | 587 | 405 | 306 | 438 | 853 | 375 | 667 | 665 | 890 | the same, bgrep |
| Either of two names in the tree | **95.8** | 1,008 | 1,067 | 144 | 104 | 146 | 949 | 1,047 | 8,426 | 643 | 2,223 | 1.1x faster, bgrep |
| The same, upper or lower case | **99.5** | 1,208 | 1,071 | 146 | 112 | 161 | 877 | 1,775 | 10,284 | 2,197 | 8,003 | 1.1x faster, bgrep |
| A common word in the tree | **145** | 1,087 | 1,137 | (347) | (170) | (441) | (2,823) | 684 | (3,991) | (740) | (1,939) | 4.7x faster, krep |
| A pattern without any fixed text in the tree | **111** | 1,327 | 1,368 | 276 | 129 | 188 | 981 | 2,332 | 5,391 | 3,778 | 10,776 | 1.2x faster, bgrep |
| A word with an umlaut in the tree | **92.9** | 910 | 925 | 142 | 108 | 220 | 907 | 452 | 392 | 532 | 883 | 1.2x faster, bgrep |
| A pattern for words with an umlaut | **115** | 1,385 | 1,277 | 169 | 131 | 202 | (1,056) | (1,274) | (4,125) | 2,472 | (17,781) | 1.1x faster, bgrep |
| Only in header files | **24.2** | 134 | 132 | 44.7 | 24.4 | 60.1 | 113 | 87.1 | 92.8 | 89.0 | 436 | the same, bgrep |
| Search a large log | **12.7** | 254 | 248 | 27.6 | 14.6 | 46.3 | (473) | 91.5 | 211 | 357 |  | 1.2x faster, bgrep |
| A common word in a large log | **15.7** | 279 | 266 | 55.7 | 35.5 | 56.4 | (519) | 109 | 527 | 339 |  | 2.3x faster, bgrep |
| Either of two words in a large log | **17.1** | 626 | 573 | 46.7 | 24.1 | 62.0 | (625) | 972 | 10,680 | 4,865 |  | 1.4x faster, bgrep |
| Only the matching parts, from a large log | **23.2** | 370 | 364 | 61.7 | 48.1 | 69.7 | 807 | (1,072) | (588) | 4,624 |  | 2.1x faster, bgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.1 | 2.5 | 2.4 | 4.0 | 5.2 | 6.2 | 4.0 | 1.8 | 5.3 | 4.9 |  |
| Two words in an 80 KB file | 1.6 | 2.6 | 2.6 | 4.3 | 5.9 | 6.6 | 3.9 | 2.1 | 5.4 | 4.6 |  |
| Search what comes through a pipe | 1.5 | 2.5 | 2.4 | 4.1 | 5.3 | 6.2 | 3.9 | 1.8 | 5.6 |  |  |
| Search a folder of 40 files | 2.4 | 2.4 | 2.4 | 4.8 | 5.8 | 6.7 | 3.9 | 2.1 | 5.8 | 5.3 | 5.4 |
| Search thousands of small files | 3.1 | 2.6 | 2.5 | 5.1 | 6.2 | 7.3 | 3.9 | 2.0 | 10 | 5.8 | 6.2 |
| A pattern without any fixed text in them | 3.9 | 2.5 | 2.5 | 5.1 | 6.9 | 7.1 | 3.9 | 2.0 | 10 | 4.9 | 6.2 |
| A rare name in a whole source tree | 19 | 12 | 10 | 26 | 18 | 34 | 22 | 26 | 16 | 96 | 30 |
| The same in one folder, not read since the start | 5.6 | 2.6 | 2.7 | 5.7 | 7.4 | 9.6 | 3.8 | 4.1 | 13 | 12 | 7.3 |
| A rare name in the tree, on one core | 21 | 12 | 10 | 26 | 18 | 14 | 23 | 25 | 17 | 98 | 30 |
| Either of two names in the tree | 19 | 12 | 10 | 27 | 20 | 31 | 31 | 60 | 13 | 96 | 30 |
| The same, upper or lower case | 21 | 13 | 10 | 27 | 20 | 33 | 32 | 59 | 13 | 95 | 30 |
| A common word in the tree | 89 | 12 | 10 | 44 | 25 | 39 | 32 | 27 | 39 | 123 | 225 |
| A pattern without any fixed text in the tree | 19 | 12 | 10 | 26 | 21 | 33 | 31 | 62 | 12 | 97 | 30 |
| A word with an umlaut in the tree | 20 | 13 | 10 | 26 | 19 | 32 | 26 | 25 | 15 | 94 | 30 |
| A pattern for words with an umlaut | 22 | 13 | 10 | 27 | 20 | 34 | 33 | 52 | 12 | 92 | 31 |
| Only in header files | 9.9 | 4.1 | 4.0 | 6.5 | 8.6 | 9.7 | 13 | 15 | 12 | 30 | 22 |
| Search a large log | 6.0 | 2.6 | 2.7 | 361 | 6.9 | 6.3 | 360 | 359 | 5.7 | 362 |  |
| A common word in a large log | 9.5 | 2.5 | 2.7 | 361 | 7.2 | 6.3 | 361 | 360 | 10 | 367 |  |
| Either of two words in a large log | 6.2 | 2.6 | 2.6 | 361 | 7.3 | 6.6 | 360 | 359 | 5.9 | 362 |  |
| Only the matching parts, from a large log | 7.2 | 2.4 | 2.7 | 361 | 7.7 | 6.3 | 361 | 360 | 11 | 362 |  |
| the program on disk | 2.1 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.50** | 1.36 | 1.32 | 2.46 | 1.21 | 3.37 | 1.31 | 3.16 | 2.4x faster, uutils |
| Find among thousands of files | **3.15** | 8.05 | 8.49 | 6.82 | 9.11 | 8.43 | 3.96 | 4.42 | 1.3x faster, bfd |
| Find files by name in a source tree | **14.2** | 68.2 | 70.7 | 33.0 | 101 | 43.9 | 14.3 | 17.6 | the same, bfd |
| The same in one folder, not read since the start | **16.5** | 46.8 | 45.1 | 39.8 | 47.9 | 34.6 | 27.4 | 31.4 | 1.7x faster, bfd |
| Find by name on one core | 32.1 | 63.7 | 61.0 | 49.9 | 122 | 71.4 | **31.9** | 37.4 | the same, bfd |
| List every file of the tree | 14.2 | 51.6 | 49.8 | 26.3 | 113 | 40.5 | **13.7** | 16.1 | the same, bfd |
| Find large files | **28.1** | 101 | 108 | 75.1 | 116 |  |  |  | 2.7x faster, bfs |
| List folders two levels deep | **1.00** | 1.92 | 1.83 | 2.74 | 2.25 | 4.00 | 1.46 | 2.75 | 1.5x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.7 | 2.7 | 3.1 | 3.3 | 3.4 | 4.1 | 3.8 | 14 |
| Find among thousands of files | 1.3 | 2.8 | 3.3 | 4.4 | 3.5 | 5.4 | 4.8 | 14 |
| Find files by name in a source tree | 5.8 | 4.3 | 4.6 | 8.5 | 3.6 | 11 | 4.7 | 17 |
| The same in one folder, not read since the start | 1.5 | 2.7 | 3.2 | 3.7 | 3.5 | 4.7 | 4.6 | 14 |
| Find by name on one core | 5.9 | 4.2 | 4.8 | 8.7 | 3.7 | 12 | 4.8 | 16 |
| List every file of the tree | 8.5 | 4.2 | 4.6 | 8.3 | 3.4 | 11 | 4.9 | 16 |
| Find large files | 5.4 | 4.2 | 4.5 | 16 | 4.1 |  |  |  |
| List folders two levels deep | 0.8 | 2.6 | 3.1 | 3.3 | 3.2 | 4.5 | 4.1 | 14 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /second -->

## How it was measured

On December 24, 2026, on a virtual machine with 16 cores of an AMD EPYC and 32 GB, shared with others, Ubuntu 24.04. All programs took turns in each test, and their output was read through a pipe. Each test ran 5 to 200 times. A program more than 10 times slower than the fastest, and above half a second, ran only twice. "Cold" tests emptied the system's file cache before each run.

brep was commit 399da96, built with Blood 0.0.22, like bgrep and bfd.

The machine was busy with other people's work, so small jobs took two to three times as long as on a quiet one. A run just before, on a busier one, gave 45 fastest, 7 tied and 4 behind. It was settled before this run that the quieter machine counts, by GNU grep's time for one small file.

Against: GNU grep 3.11 and findutils 4.9 as the system ships them, the newest GNU grep 3.12 and findutils 4.11, ripgrep 16.0.0, ugrep 7.8.5, bgrep 0.1.9 and bfd 0.1.5 from Blood, The Silver Searcher (ag) 2.2.0, krep 4.0.0, sift of June 2026, `git grep --no-index` 2.43, fastripgrep (frg) 0.3.0 without its index, fd 10.5.2, bfs 4.1.7, fdf 0.9.8 and uutils' find 0.11.0. Each was told to search everything, hidden and ignored files too, as grep and find do. Left out: tools that need an index first, such as zoekt, and hypergrep, which didn't build.

What to know when reading them:

- Tests with many threads are noisy. The same program can take twice as long a minute later, so differences below 10% may turn around in the next run.
- An empty field means that the program can't do that test in this form.
- brep pays for its speed in large trees with memory: finished output waits for its turn. With very many matches that was 131 MB, where bgrep took 19 and GNU grep 4.
- The size on disk doesn't include shared libraries. brep, ripgrep and fd need none.

[`test/opponents.sh`](../test/opponents.sh) fetches the others, and this measures it all again and draws the picture:

```sh
export OPP=~/opp/bin TREES=~/trees BIN=$PWD/dist/linux-x86_64
test/climb.py /tmp/first && SECOND=1 test/climb.py /tmp/second && docs/draw.py /tmp/first.json /tmp/second.json
```
