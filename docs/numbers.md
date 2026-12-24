# Numbers

<!-- count -->
Fastest in 45 of 56 tests, tied in 7, behind in 4.
<!-- /count -->

Medians in milliseconds. Bold is the fastest. Brackets mean that the program found something else than GNU, so it doesn't count. "Tied" is less than 5% apart. The count takes both sets of tests together.

## First set

A Linux source tree (7.4: 97,000 files, 1.8 GB), 24,000 made-up files, and a made-up log of 1.1 GB, on 16 cores.

<!-- first -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.59** | 1.48 | 1.40 | 1.91 | 1.58 | 3.17 | (5.24) | 0.92 | 6.67 | 5.00 |  | 1.5x faster, krep |
| Two words in an 80 KB file | **0.81** | 1.83 | 1.74 | 2.32 | 2.09 | 3.75 | (6.75) | 1.34 | 11.3 | 7.32 |  | 1.6x faster, krep |
| Search what comes through a pipe | **1.97** | 2.42 | 2.49 | 3.53 | 2.98 | 4.67 | 5.66 | 2.09 | 12.7 |  |  | 1.1x faster, krep |
| Search a folder of 40 files | **1.14** | 2.28 | 2.13 | 11.0 | 7.34 | 8.84 | 10.7 | 3.92 | 14.3 | 9.10 | 3.11 | 1.9x faster, GNU, newest |
| Search thousands of small files | **19.2** | 96.2 | 99.8 | 59.0 | 41.2 | 62.3 | 312 | 128 | 127 | 281 | 250 | 2.1x faster, bgrep |
| A pattern without any fixed text in them | **20.6** | 149 | 148 | 55.8 | 35.6 | 61.9 | 305 | 152 | 212 | 262 | 462 | 1.7x faster, bgrep |
| A rare name in a whole source tree | **88.7** | 1,185 | 1,205 | 287 | 172 | 326 | 1,820 | 1,809 | 707 | 1,552 | 1,579 | 1.9x faster, bgrep |
| The same in one folder, not read since the start | **31.6** | 410 | 386 | 50.6 | 43.0 | 58.9 | 90.8 | 75.3 | 46.1 | 64.6 | 269 | 1.4x faster, bgrep |
| A rare name in the tree, on one core | 449 | 1,148 | 1,146 | 669 | **448** | 761 | 1,449 | 647 | 1,512 | 1,094 | 1,558 | the same, bgrep |
| Either of two names in the tree | **59.9** | 2,578 | 2,915 | 211 | 150 | 231 | 2,659 | 4,452 | 7,546 | 1,732 | 3,683 | 2.5x faster, bgrep |
| The same, upper or lower case | **61.9** | 2,870 | 2,848 | 203 | 147 | 230 | 1,700 | 6,723 | 7,254 | 2,851 | 14,253 | 2.4x faster, bgrep |
| A common word in the tree | **275** | 1,938 | 2,130 | 971 | 634 | 980 | 3,707 | 2,346 | 5,705 | 2,411 | 2,965 | 2.3x faster, bgrep |
| A pattern without any fixed text in the tree | **184** | 4,655 | 4,884 | 422 | 192 | 300 | 3,263 | 11,535 | 9,996 | 10,817 | 33,985 | the same, bgrep |
| A word with an umlaut in the tree | **82.4** | 1,367 | 1,380 | 230 | 147 | 251 | 1,452 | 931 | 546 | 1,235 | 1,288 | 1.8x faster, bgrep |
| A pattern for words with an umlaut | **55.3** | 1,390 | 1,482 | 202 | 171 | (485) | (1,578) | (2,269) | (3,570) | 2,279 | 30,664 | 3.1x faster, bgrep |
| Only in header files | **26.2** | 333 | 337 | 79.3 | 69.3 | 109 | 397 | 221 | 156 | 425 | 773 | 2.6x faster, bgrep |
| Search a large log | **23.6** | 714 | 721 | 80.3 | 57.1 | 150 | (1,357) | 237 | 640 | 941 |  | 2.4x faster, bgrep |
| A common word in a large log | **18.8** | 769 | 778 | 137 | 142 | 152 | (1,625) | 242 | 1,613 | 1,009 |  | 7.3x faster, ripgrep |
| Either of two words in a large log | **17.6** | 1,716 | 1,763 | 103 | 64.9 | 156 | (2,015) | 2,707 | 37,381 | 14,552 |  | 3.7x faster, bgrep |
| Only the matching parts, from a large log | **24.9** | 945 | 1,194 | 184 | 141 | 210 | 2,451 | (3,100) | (2,249) | 13,708 |  | 5.7x faster, bgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.5 | 2.4 | 2.3 | 4.3 | 5.4 | 6.4 | 4.0 | 1.8 | 8.7 | 5.2 |  |
| Two words in an 80 KB file | 2.1 | 2.5 | 2.5 | 4.3 | 6.0 | 6.8 | 4.0 | 2.0 | 8.5 | 4.7 |  |
| Search what comes through a pipe | 1.6 | 2.3 | 2.4 | 4.4 | 5.5 | 6.4 | 4.0 | 1.6 | 9.0 |  |  |
| Search a folder of 40 files | 1.7 | 2.4 | 2.3 | 5.7 | 6.0 | 6.8 | 4.0 | 2.1 | 9.0 | 5.1 | 5.7 |
| Search thousands of small files | 6.5 | 2.5 | 2.5 | 8.2 | 7.8 | 7.4 | 4.0 | 2.0 | 28 | 6.2 | 8.4 |
| A pattern without any fixed text in them | 6.9 | 2.4 | 2.3 | 8.4 | 8.3 | 8.2 | 4.3 | 2.0 | 26 | 5.8 | 8.3 |
| A rare name in a whole source tree | 35 | 3.5 | 3.2 | 13 | 23 | 12 | 45 | 45 | 43 | 139 | 31 |
| The same in one folder, not read since the start | 11 | 2.4 | 2.6 | 7.1 | 11 | 9.3 | 4.0 | 3.2 | 21 | 9.5 | 7.4 |
| A rare name in the tree, on one core | 35 | 3.5 | 3.3 | 14 | 17 | 6.5 | 55 | 69 | 42 | 144 | 31 |
| Either of two names in the tree | 37 | 3.6 | 3.4 | 15 | 17 | 13 | 59 | 106 | 26 | 138 | 31 |
| The same, upper or lower case | 38 | 3.8 | 3.4 | 14 | 16 | 15 | 74 | 108 | 30 | 159 | 31 |
| A common word in the tree | 129 | 3.5 | 3.3 | 15 | 17 | 20 | 66 | 74 | 29 | 141 | 309 |
| A pattern without any fixed text in the tree | 34 | 3.6 | 3.2 | 13 | 18 | 17 | 65 | 105 | 29 | 157 | 31 |
| A word with an umlaut in the tree | 35 | 3.6 | 3.3 | 14 | 17 | 12 | 51 | 59 | 38 | 129 | 31 |
| A pattern for words with an umlaut | 50 | 3.6 | 3.4 | 14 | 17 | 29 | 48 | 104 | 28 | 164 | 31 |
| Only in header files | 35 | 3.1 | 3.0 | 11 | 14 | 10 | 55 | 66 | 27 | 136 | 31 |
| Search a large log | 16 | 2.6 | 2.7 | 1076 | 7.1 | 6.4 | 1074 | 1074 | 8.9 | 1077 |  |
| A common word in a large log | 40 | 2.6 | 2.7 | 1076 | 7.3 | 6.4 | 1077 | 1076 | 12 | 1092 |  |
| Either of two words in a large log | 18 | 2.6 | 2.7 | 1076 | 7.6 | 6.7 | 1075 | 1074 | 9.0 | 1077 |  |
| Only the matching parts, from a large log | 22 | 2.5 | 2.7 | 1076 | 7.4 | 6.4 | 1076 | 1074 | 11 | 1078 |  |
| the program on disk | 2.1 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.50** | 1.29 | 1.33 | 2.86 | 1.19 | 5.17 | 1.19 | 4.22 | 2.4x faster, bfd |
| Find among thousands of files | **7.27** | 17.8 | 18.8 | 24.3 | 28.5 | 61.1 | 9.37 | 13.5 | 1.3x faster, bfd |
| Find files by name in a source tree | **13.8** | 95.9 | 101 | 81.0 | 151 | 81.9 | 20.8 | 24.3 | 1.5x faster, bfd |
| The same in one folder, not read since the start | **7.22** | 27.6 | 27.9 | 25.6 | 21.9 | 11.9 | 10.7 | 15.0 | 1.5x faster, bfd |
| Find by name on one core | 48.7 | 96.8 | 97.9 | 83.3 | 209 | 99.9 | **47.5** | 57.9 | the same, bfd |
| List every file of the tree | **48.9** | 128 | 134 | 177 | 222 | 199 | 68.3 | 81.9 | 1.4x faster, bfd |
| Find large files | **62.1** | 192 | 190 | 1,028 | 274 |  |  |  | 3.1x faster, GNU, newest |
| List folders two levels deep | 8.94 | 6.75 | **6.69** | 18.7 | 12.8 | 36.1 | 9.20 | 25.0 | 1.3x slower, GNU, newest |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.6 | 2.6 | 3.2 | 3.4 | 3.6 | 5.4 | 4.0 | 14 |
| Find among thousands of files | 2.1 | 2.9 | 3.2 | 4.2 | 3.6 | 10 | 6.0 | 27 |
| Find files by name in a source tree | 8.0 | 3.0 | 3.5 | 8.4 | 3.9 | 22 | 6.9 | 33 |
| The same in one folder, not read since the start | 1.9 | 2.8 | 3.2 | 3.5 | 3.6 | 7.3 | 4.7 | 21 |
| Find by name on one core | 7.8 | 3.1 | 3.5 | 8.5 | 3.8 | 16 | 6.7 | 33 |
| List every file of the tree | 12 | 3.0 | 3.4 | 8.4 | 3.6 | 22 | 6.4 | 32 |
| Find large files | 6.1 | 2.9 | 3.3 | 19 | 4.1 |  |  |  |
| List folders two levels deep | 1.1 | 2.5 | 3.1 | 3.4 | 3.3 | 6.6 | 4.3 | 18 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /first -->

## Second set

The Node.js source tree and other made-up files, on 4 cores. It isn't looked at while making brep faster, so it shows whether a gain is real.

<!-- second -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **1.12** | 2.36 | 1.96 | 2.75 | 2.42 | 4.82 | (11.4) | 1.17 | 5.02 | 5.92 |  | the same, krep |
| Two words in an 80 KB file | **1.71** | 3.20 | 3.13 | 3.82 | 2.94 | 5.53 | (13.9) | 2.37 | 19.4 | 13.1 |  | 1.4x faster, krep |
| Search what comes through a pipe | **3.15** | 3.79 | 4.08 | 5.21 | 4.16 | 6.62 | 6.37 | 3.59 | 6.02 |  |  | 1.1x faster, krep |
| Search a folder of 40 files | 6.15 | 4.01 | **3.73** | 8.06 | 6.35 | 12.2 | 16.5 | 5.15 | 8.75 | 9.65 | 5.63 | 1.6x slower, GNU, newest |
| Search thousands of small files | 23.3 | 56.0 | 54.5 | 35.1 | **20.0** | 45.9 | 164 | 61.2 | 120 | 78.8 | 91.1 | 1.2x slower, bgrep |
| A pattern without any fixed text in them | **22.7** | 110 | 113 | 36.8 | 26.2 | 49.2 | 200 | 77.5 | 327 | 97.0 | 174 | 1.2x faster, bgrep |
| A rare name in a whole source tree | **86.4** | 541 | 538 | 147 | 98.7 | 277 | 1,200 | 657 | 509 | 625 | 874 | 1.1x faster, bgrep |
| The same in one folder, not read since the start | **109** | 670 | 715 | 225 | 200 | 140 | 311 | 175 | 273 | 190 | 562 | 1.3x faster, ugrep |
| A rare name in the tree, on one core | 262 | 536 | 567 | 364 | **262** | 414 | 1,171 | 336 | 649 | 619 | 883 | the same, bgrep |
| Either of two names in the tree | **78.0** | 939 | 912 | 129 | 94.7 | 164 | 1,459 | 1,307 | 10,285 | 694 | 2,319 | 1.2x faster, bgrep |
| The same, upper or lower case | **89.1** | 1,045 | 1,134 | 137 | 103 | 161 | 1,445 | 2,465 | 9,043 | 2,552 | 8,636 | 1.2x faster, bgrep |
| A common word in the tree | **162** | 1,476 | 1,354 | (1,012) | (555) | (1,143) | (4,718) | 1,202 | (4,182) | (1,330) | (2,126) | 7.4x faster, krep |
| A pattern without any fixed text in the tree | **110** | 1,376 | 1,208 | 263 | 125 | 218 | 980 | 2,284 | 4,867 | 3,831 | 10,079 | 1.1x faster, bgrep |
| A word with an umlaut in the tree | **77.0** | 822 | 799 | 115 | 89.2 | 151 | 830 | 271 | 325 | 421 | 730 | 1.2x faster, bgrep |
| A pattern for words with an umlaut | 168 | 1,300 | 1,275 | 165 | **140** | 297 | (1,394) | (1,523) | (5,097) | 3,240 | (17,991) | 1.2x slower, bgrep |
| Only in header files | 30.0 | 121 | 120 | 53.4 | **29.4** | 70.9 | 135 | 127 | 139 | 106 | 412 | the same, bgrep |
| Search a large log | **17.8** | 251 | 244 | 30.0 | 23.5 | 50.1 | (484) | 92.4 | 207 | 302 |  | 1.3x faster, bgrep |
| A common word in a large log | **24.9** | 302 | 326 | 108 | 67.4 | 82.6 | (595) | 141 | 767 | 354 |  | 2.7x faster, bgrep |
| Either of two words in a large log | **15.0** | 582 | 569 | 38.6 | 20.1 | 55.0 | (626) | 822 | 10,061 | 4,241 |  | 1.3x faster, bgrep |
| Only the matching parts, from a large log | **20.9** | 327 | 351 | 53.2 | 64.7 | 64.9 | 773 | (944) | (540) | 4,449 |  | 2.5x faster, ripgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.3 | 2.4 | 2.5 | 4.3 | 5.4 | 6.4 | 4.0 | 1.8 | 5.4 | 5.1 |  |
| Two words in an 80 KB file | 1.9 | 2.5 | 2.6 | 4.5 | 6.0 | 6.8 | 3.9 | 2.1 | 5.5 | 5.1 |  |
| Search what comes through a pipe | 1.5 | 2.5 | 2.5 | 4.3 | 5.5 | 6.4 | 4.0 | 1.6 | 5.7 |  |  |
| Search a folder of 40 files | 2.4 | 2.4 | 2.4 | 4.9 | 5.9 | 6.8 | 3.9 | 2.1 | 6.0 | 5.2 | 5.6 |
| Search thousands of small files | 3.2 | 2.6 | 2.5 | 5.2 | 6.3 | 7.0 | 4.1 | 2.1 | 13 | 6.1 | 6.4 |
| A pattern without any fixed text in them | 3.9 | 2.5 | 2.4 | 5.4 | 6.8 | 7.3 | 4.0 | 2.3 | 12 | 5.2 | 6.3 |
| A rare name in a whole source tree | 21 | 12 | 10 | 27 | 18 | 30 | 23 | 17 | 25 | 94 | 30 |
| The same in one folder, not read since the start | 5.7 | 2.5 | 2.7 | 5.8 | 7.6 | 9.7 | 4.0 | 3.6 | 15 | 11 | 7.4 |
| A rare name in the tree, on one core | 18 | 12 | 10 | 26 | 19 | 14 | 21 | 18 | 20 | 98 | 30 |
| Either of two names in the tree | 19 | 12 | 10 | 25 | 19 | 33 | 28 | 55 | 12 | 95 | 30 |
| The same, upper or lower case | 21 | 13 | 10 | 28 | 19 | 33 | 24 | 49 | 13 | 93 | 30 |
| A common word in the tree | 105 | 12 | 10 | 39 | 28 | 40 | 32 | 28 | 44 | 116 | 225 |
| A pattern without any fixed text in the tree | 19 | 12 | 10 | 27 | 19 | 29 | 30 | 51 | 12 | 96 | 30 |
| A word with an umlaut in the tree | 18 | 13 | 10 | 26 | 20 | 31 | 21 | 25 | 20 | 96 | 30 |
| A pattern for words with an umlaut | 22 | 13 | 10 | 27 | 20 | 34 | 36 | 59 | 13 | 94 | 31 |
| Only in header files | 11 | 4.1 | 4.0 | 6.4 | 8.8 | 9.7 | 15 | 10 | 14 | 31 | 22 |
| Search a large log | 6.0 | 2.6 | 2.7 | 362 | 7.0 | 6.3 | 360 | 359 | 5.9 | 362 |  |
| A common word in a large log | 12 | 2.6 | 2.7 | 362 | 7.2 | 6.5 | 361 | 360 | 11 | 368 |  |
| Either of two words in a large log | 6.5 | 2.6 | 2.7 | 362 | 7.3 | 6.7 | 360 | 359 | 5.9 | 362 |  |
| Only the matching parts, from a large log | 8.7 | 2.5 | 2.7 | 362 | 7.6 | 6.4 | 361 | 360 | 10 | 363 |  |
| the program on disk | 2.1 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.55** | 1.47 | 1.41 | 2.86 | 1.31 | 3.64 | 1.21 | 3.10 | 2.2x faster, bfd |
| Find among thousands of files | **3.17** | 7.23 | 7.88 | 7.17 | 10.0 | 8.77 | 3.91 | 4.51 | 1.2x faster, bfd |
| Find files by name in a source tree | **13.8** | 57.1 | 60.4 | 31.3 | 99.2 | 39.8 | 14.5 | 16.7 | 1.1x faster, bfd |
| The same in one folder, not read since the start | **21.2** | 62.6 | 57.1 | 44.5 | 46.6 | 23.9 | 25.6 | 33.1 | 1.1x faster, fd |
| Find by name on one core | 34.2 | 69.4 | 70.4 | 58.3 | 132 | 71.4 | **33.7** | 40.6 | the same, bfd |
| List every file of the tree | **17.4** | 57.7 | 55.0 | 36.3 | 113 | 50.1 | 20.5 | 23.5 | 1.2x faster, bfd |
| Find large files | **33.6** | 114 | 113 | 91.6 | 131 |  |  |  | 2.7x faster, bfs |
| List folders two levels deep | **1.22** | 2.18 | 2.23 | 4.50 | 2.79 | 5.48 | 1.76 | 3.87 | 1.4x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.6 | 2.6 | 3.2 | 3.4 | 3.5 | 4.1 | 4.0 | 15 |
| Find among thousands of files | 1.3 | 2.7 | 3.2 | 4.4 | 3.6 | 5.6 | 4.8 | 15 |
| Find files by name in a source tree | 6.4 | 4.3 | 4.7 | 8.5 | 3.8 | 12 | 4.8 | 17 |
| The same in one folder, not read since the start | 1.5 | 2.8 | 3.2 | 3.8 | 3.6 | 4.8 | 4.5 | 15 |
| Find by name on one core | 6.6 | 4.4 | 4.7 | 8.5 | 3.8 | 12 | 4.9 | 17 |
| List every file of the tree | 8.1 | 4.1 | 4.6 | 8.5 | 3.5 | 13 | 4.9 | 16 |
| Find large files | 5.1 | 4.2 | 4.6 | 16 | 4.1 |  |  |  |
| List folders two levels deep | 0.8 | 2.6 | 3.1 | 3.3 | 3.4 | 4.7 | 4.1 | 12 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /second -->

## How it was measured

On December 24, 2026, on a virtual machine with 16 cores of an AMD EPYC and 32 GB, shared with others, Ubuntu 24.04. All programs took turns in each test, and their output was read through a pipe. Each test ran 5 to 200 times. A program more than 10 times slower than the fastest, and above half a second, ran only twice. "Cold" tests emptied the system's file cache before each run.

brep was commit 399da96, built with Blood 0.0.22, like bgrep and bfd.

The machine was busy with other people's work during this run: every program took two to four times as long for small jobs as in a run of an earlier build on the same day, where brep was fastest in 50 tests, tied in 6 and behind in none. That build read files less carefully.

Against: GNU grep 3.11 and findutils 4.9 as the system ships them, the newest GNU grep 3.12 and findutils 4.11, ripgrep 16.0.0, ugrep 7.8.5, bgrep 0.1.9 and bfd 0.1.5 from Blood, The Silver Searcher (ag) 2.2.0, krep 4.0.0, sift of June 2026, `git grep --no-index` 2.43, fastripgrep (frg) 0.3.0 without its index, fd 10.5.2, bfs 4.1.7, fdf 0.9.8 and uutils' find 0.11.0. Each was told to search everything, hidden and ignored files too, as grep and find do. Left out: tools that need an index first, such as zoekt, and hypergrep, which didn't build.

What to know when reading them:

- Tests with many threads are noisy. The same program can take twice as long a minute later, so differences below 10% may turn around in the next run.
- An empty field means that the program can't do that test in this form.
- brep pays for its speed in large trees with memory: finished output waits for its turn. With very many matches that was 129 MB, where bgrep took 17 and GNU grep 4.
- The size on disk doesn't include shared libraries. brep, ripgrep and fd need none.

[`test/opponents.sh`](../test/opponents.sh) fetches the others, and this measures it all again and draws the picture:

```sh
export OPP=~/opp/bin TREES=~/trees BIN=$PWD/dist/linux-x86_64
test/climb.py /tmp/first && SECOND=1 test/climb.py /tmp/second && docs/draw.py /tmp/first.json /tmp/second.json
```
