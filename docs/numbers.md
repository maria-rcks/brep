# Numbers

<!-- count -->
Fastest in 39 of 56 tests, tied in 9, behind in 8.
<!-- /count -->

Medians in milliseconds. Bold is the fastest. Brackets mean that the program found something else than GNU, so it doesn't count. A tie means the slower median is less than 5% above the faster one. The count takes both sets of tests together.

## First set

A Linux source tree (7.4: 97,000 files, 1.8 GB), 24,000 made-up files, and a made-up log of 1.1 GB, on 16 cores.

<!-- first -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **1.10** | 2.11 | 1.88 | 3.35 | 2.42 | 5.15 | (9.31) | 1.47 | 13.6 | 9.00 |  | 1.3x faster, krep |
| Search 80 KB for either of two words | **1.22** | 2.41 | 2.21 | 3.41 | 2.76 | 5.10 | (8.98) | 1.77 | 15.9 | 9.78 |  | 1.5x faster, krep |
| Search 80 KB through a pipe | **1.96** | 2.29 | 2.17 | 3.46 | 2.83 | 4.86 | 5.85 | 2.01 | 11.2 |  |  | the same, krep |
| Search a folder of 40 files | **1.37** | 2.34 | 2.07 | 10.1 | 6.34 | 9.55 | 10.6 | 4.28 | 11.4 | 10.0 | 3.26 | 1.5x faster, GNU, newest |
| Search 24,000 small files | **18.7** | 120 | 118 | 54.0 | 37.0 | 68.7 | 390 | 190 | 128 | 318 | 323 | 2.0x faster, bgrep |
| A pattern without fixed text in 24,000 files | **21.7** | 189 | 193 | 54.1 | 41.1 | 70.3 | 440 | 285 | 245 | 356 | 783 | 1.9x faster, bgrep |
| A rare name in a whole source tree | **79.9** | 1,362 | 1,329 | 215 | 176 | 243 | 1,742 | 787 | 515 | 1,476 | 2,049 | 2.2x faster, bgrep |
| The same in one folder, not read since the start | **103** | 1,203 | 1,082 | 322 | 118 | 134 | 355 | 279 | 178 | 198 | 1,233 | 1.1x faster, bgrep |
| A rare name in the tree, on one core | 639 | 1,343 | 1,374 | 848 | **635** | 1,046 | 1,836 | 799 | 1,976 | 1,524 | 1,965 | the same, bgrep |
| Either of two names in the tree | **140** | 3,375 | 3,574 | 305 | 203 | 317 | 3,799 | 6,965 | 10,941 | 4,555 | 7,769 | 1.4x faster, bgrep |
| The same, upper or lower case | **111** | 3,790 | 3,850 | 276 | 214 | 295 | 3,623 | 12,425 | 9,299 | 4,335 | 30,350 | 1.9x faster, bgrep |
| A common word in the tree | **162** | 2,262 | 2,389 | 674 | 262 | 869 | 6,223 | 2,533 | 7,923 | 2,146 | 4,174 | 1.6x faster, bgrep |
| A pattern without any fixed text in the tree | **144** | 5,592 | 5,788 | 402 | 202 | 303 | 3,455 | 14,725 | 6,432 | 7,341 | 44,220 | 1.4x faster, bgrep |
| A word with an umlaut in the tree | **76.7** | 1,625 | 1,652 | 192 | 184 | 238 | 2,083 | 964 | 489 | 1,574 | 1,710 | 2.4x faster, bgrep |
| A pattern for words with an umlaut | **138** | 2,034 | 2,001 | 291 | 225 | (868) | (3,853) | (4,429) | (5,033) | 3,441 | 56,836 | 1.6x faster, bgrep |
| Only in `*.h` files | **55.5** | 467 | 469 | 121 | 97.6 | 182 | 641 | 445 | 269 | 583 | 1,125 | 1.8x faster, bgrep |
| Search a large log | **39.2** | 845 | 916 | 109 | 91.1 | 226 | (1,992) | 252 | 866 | 1,371 |  | 2.3x faster, bgrep |
| A common word in a large log | **62.4** | 1,013 | 1,002 | 171 | 286 | 254 | (2,253) | 296 | 2,516 | 1,518 |  | 2.7x faster, ripgrep |
| Either of two words in a large log | **30.3** | 2,062 | 2,262 | 150 | 103 | 256 | (2,743) | 3,947 | 56,299 | 23,188 |  | 3.4x faster, bgrep |
| Only the matching parts, from a large log | **30.5** | 1,282 | 1,302 | 180 | 195 | 283 | 3,031 | (4,249) | (2,225) | 17,337 |  | 5.9x faster, ripgrep |

| grep, peak MiB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.4 | 2.4 | 2.5 | 4.3 | 5.4 | 6.4 | 4.0 | 1.8 | 9.0 | 5.2 |  |
| Search 80 KB for either of two words | 1.7 | 2.6 | 2.6 | 4.3 | 6.0 | 6.8 | 4.0 | 2.0 | 8.8 | 4.6 |  |
| Search 80 KB through a pipe | 1.4 | 2.3 | 2.3 | 4.4 | 5.3 | 6.3 | 4.0 | 1.6 | 9.2 |  |  |
| Search a folder of 40 files | 1.7 | 2.4 | 2.4 | 6.1 | 5.9 | 6.8 | 4.0 | 2.1 | 7.2 | 5.2 | 5.3 |
| Search 24,000 small files | 6.4 | 2.6 | 2.5 | 8.3 | 11 | 7.4 | 4.0 | 2.1 | 24 | 6.2 | 7.8 |
| A pattern without fixed text in 24,000 files | 7.2 | 2.4 | 2.4 | 8.4 | 9.6 | 7.4 | 4.5 | 2.1 | 24 | 5.8 | 8.0 |
| A rare name in a whole source tree | 34 | 3.5 | 3.3 | 14 | 20 | 14 | 60 | 51 | 36 | 139 | 31 |
| The same in one folder, not read since the start | 9.1 | 2.4 | 2.5 | 6.8 | 12 | 9.3 | 3.9 | 3.0 | 17 | 9.7 | 6.9 |
| A rare name in the tree, on one core | 37 | 3.5 | 3.3 | 14 | 20 | 6.4 | 54 | 62 | 36 | 139 | 31 |
| Either of two names in the tree | 36 | 3.6 | 3.3 | 14 | 20 | 13 | 67 | 95 | 26 | 144 | 31 |
| The same, upper or lower case | 39 | 3.7 | 3.4 | 14 | 17 | 13 | 59 | 104 | 29 | 150 | 31 |
| A common word in the tree | 133 | 3.5 | 3.3 | 14 | 18 | 19 | 72 | 54 | 28 | 147 | 309 |
| A pattern without any fixed text in the tree | 37 | 3.6 | 3.3 | 14 | 16 | 14 | 65 | 107 | 25 | 154 | 31 |
| A word with an umlaut in the tree | 36 | 3.6 | 3.3 | 14 | 21 | 14 | 53 | 58 | 40 | 129 | 31 |
| A pattern for words with an umlaut | 53 | 3.6 | 3.4 | 15 | 19 | 29 | 65 | 101 | 25 | 151 | 31 |
| Only in `*.h` files | 35 | 3.1 | 3.0 | 11 | 14 | 10 | 49 | 61 | 31 | 129 | 31 |
| Search a large log | 17 | 2.6 | 2.7 | 1076 | 7.1 | 6.4 | 1074 | 1074 | 8.3 | 1077 |  |
| A common word in a large log | 42 | 2.6 | 2.6 | 1076 | 7.3 | 6.4 | 1077 | 1076 | 11 | 1093 |  |
| Either of two words in a large log | 17 | 2.5 | 2.6 | 1076 | 7.4 | 6.8 | 1074 | 1074 | 8.7 | 1076 |  |
| Only the matching parts, from a large log | 23 | 2.5 | 2.7 | 1076 | 7.8 | 6.5 | 1076 | 1074 | 11 | 1078 |  |
| program on disk (MB) | 2.1 | 0.2 | 0.2 | 5.2 | 3.9 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.0 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.85** | 1.90 | 1.98 | 5.34 | 1.90 | 8.60 | 1.68 | 8.59 | 2.0x faster, bfd |
| Find among 24,000 files | **4.15** | 19.1 | 18.6 | 17.2 | 28.7 | 13.5 | 5.68 | 8.24 | 1.4x faster, bfd |
| Find files by name in a source tree | **11.9** | 111 | 111 | 64.9 | 192 | 32.3 | 14.2 | 14.6 | 1.2x faster, bfd |
| The same in one folder, not read since the start | 18.1 | 53.4 | 52.2 | 48.9 | 48.4 | **17.9** | 21.3 | 24.6 | the same, fd |
| Find by name on one core | 56.9 | 112 | 115 | 89.5 | 247 | 112 | **55.4** | 69.3 | the same, bfd |
| List every file of the tree | **19.1** | 101 | 98.5 | 67.8 | 228 | 82.6 | 31.6 | 25.6 | 1.3x faster, fdf |
| Find large files | **31.3** | 209 | 216 | 211 | 267 |  |  |  | 6.7x faster, GNU |
| List folders two levels deep | **2.70** | 4.24 | 4.20 | 7.19 | 6.94 | 12.0 | 4.10 | 9.03 | 1.5x faster, bfd |

| find, peak MiB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.6 | 2.6 | 3.1 | 3.4 | 3.5 | 5.4 | 4.0 | 17 |
| Find among 24,000 files | 2.0 | 2.9 | 3.2 | 4.2 | 3.5 | 10 | 6.3 | 27 |
| Find files by name in a source tree | 7.6 | 3.1 | 3.6 | 8.5 | 3.8 | 19 | 6.8 | 33 |
| The same in one folder, not read since the start | 1.8 | 2.7 | 3.2 | 3.5 | 3.6 | 7.1 | 4.7 | 25 |
| Find by name on one core | 7.8 | 3.1 | 3.6 | 8.2 | 3.8 | 17 | 6.8 | 33 |
| List every file of the tree | 12 | 2.9 | 3.3 | 8.4 | 3.5 | 20 | 7.0 | 32 |
| Find large files | 5.8 | 2.9 | 3.3 | 19 | 4.1 |  |  |  |
| List folders two levels deep | 0.8 | 2.6 | 3.2 | 3.3 | 3.2 | 6.9 | 4.5 | 20 |
| program on disk (MB) | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /first -->

## Second set

The second set used the Node.js source tree, 8,000 generated files and a 375 MB log on 4 cores. The small folder held 120 files. The filtered search covered `*.cc` files.

<!-- second -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.80** | 1.66 | 1.57 | 2.44 | 1.85 | 4.23 | (6.75) | 1.11 | 3.91 | 4.82 |  | 1.4x faster, krep |
| Search 220 KB for either of two words | **1.21** | 2.21 | 2.25 | 2.76 | 2.38 | 4.39 | (7.35) | 2.04 | 15.9 | 9.31 |  | 1.7x faster, krep |
| Search 220 KB through a pipe | **1.18** | 1.64 | 1.65 | 2.58 | 2.00 | 3.90 | 4.52 | 1.48 | 3.62 |  |  | 1.3x faster, krep |
| Search a folder of 120 files | **1.78** | 2.86 | 2.98 | 5.88 | 4.51 | 9.62 | 11.4 | 3.79 | 5.83 | 7.19 | 4.64 | 1.6x faster, GNU |
| Search 8,000 small files | 22.6 | 61.9 | 67.0 | 28.8 | **18.5** | 48.4 | 156 | 74.0 | 67.0 | 65.9 | 116 | 1.2x slower, bgrep |
| A pattern without fixed text in 8,000 files | 22.2 | 123 | 124 | 29.7 | **19.5** | 49.7 | 201 | 121 | 250 | 98.2 | 241 | 1.1x slower, bgrep |
| A rare name in a whole source tree | 122 | 680 | 681 | 167 | **116** | 254 | 1,396 | 662 | 406 | 692 | 1,233 | the same, bgrep |
| The same in one folder, not read since the start | **183** | 1,765 | 1,530 | 482 | 447 | 228 | 563 | 487 | 636 | 404 | 1,664 | 1.2x faster, ugrep |
| A rare name in the tree, on one core | **373** | 671 | 672 | 530 | 384 | 603 | 1,337 | 455 | 883 | 832 | 1,149 | the same, bgrep |
| Either of two names in the tree | 145 | 1,195 | 1,216 | 173 | **124** | 212 | 1,578 | 2,001 | 12,419 | 1,061 | 3,017 | 1.2x slower, bgrep |
| The same, upper or lower case | **134** | 1,429 | 1,393 | 194 | 143 | 306 | 2,301 | 3,535 | 12,156 | 4,370 | 12,671 | 1.1x faster, bgrep |
| A common word in the tree | **341** | 2,065 | 2,032 | (1,318) | (964) | (1,655) | (6,526) | 1,820 | (6,881) | (1,846) | (3,222) | 5.3x faster, krep |
| A pattern without any fixed text in the tree | 188 | 1,835 | 1,941 | 385 | **168** | 570 | 3,114 | 4,410 | 9,358 | 8,012 | 16,999 | 1.1x slower, bgrep |
| A word with an umlaut in the tree | 134 | 998 | 1,034 | 178 | **131** | 307 | 1,622 | 925 | 567 | 700 | 1,116 | the same, bgrep |
| A pattern for words with an umlaut | 195 | 1,627 | 1,627 | 227 | **158** | 430 | (2,337) | (2,475) | (6,635) | 4,492 | (30,954) | 1.2x slower, bgrep |
| Only in `*.cc` files | 34.1 | 155 | 155 | 61.7 | **32.8** | 102 | 166 | 167 | 157 | 151 | 566 | the same, bgrep |
| Search a large log | **28.5** | 288 | 292 | 41.1 | 69.8 | 85.0 | (703) | 104 | 300 | 470 |  | 1.4x faster, ripgrep |
| A common word in a large log | **35.7** | 391 | 397 | 99.6 | 94.2 | 97.9 | (779) | 117 | 1,044 | 548 |  | 2.6x faster, bgrep |
| Either of two words in a large log | **33.4** | 747 | 708 | 63.0 | 103 | 99.8 | (916) | 1,338 | 20,466 | 7,867 |  | 1.9x faster, ripgrep |
| Only the matching parts, from a large log | **61.7** | 511 | 482 | 88.0 | 212 | 136 | 1,118 | (1,481) | (1,006) | 6,816 |  | 1.4x faster, ripgrep |

| grep, peak MiB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.4 | 2.5 | 2.5 | 4.3 | 5.4 | 6.3 | 3.9 | 1.8 | 5.7 | 5.1 |  |
| Search 220 KB for either of two words | 1.9 | 2.5 | 2.6 | 4.5 | 6.1 | 6.7 | 4.0 | 2.1 | 5.8 | 4.9 |  |
| Search 220 KB through a pipe | 1.5 | 2.5 | 2.5 | 4.3 | 5.4 | 6.3 | 4.0 | 1.8 | 5.9 |  |  |
| Search a folder of 120 files | 1.7 | 2.5 | 2.4 | 5.1 | 5.9 | 6.8 | 3.8 | 2.1 | 6.0 | 5.6 | 5.5 |
| Search 8,000 small files | 3.6 | 2.6 | 2.5 | 5.3 | 6.3 | 7.0 | 4.1 | 2.0 | 14 | 6.0 | 6.2 |
| A pattern without fixed text in 8,000 files | 4.3 | 2.5 | 2.4 | 5.3 | 6.8 | 7.0 | 4.0 | 2.1 | 11 | 5.2 | 6.2 |
| A rare name in a whole source tree | 18 | 12 | 10 | 26 | 18 | 33 | 20 | 22 | 18 | 90 | 30 |
| The same in one folder, not read since the start | 5.6 | 2.6 | 2.7 | 5.7 | 7.6 | 9.5 | 4.0 | 3.8 | 13 | 12 | 7.3 |
| A rare name in the tree, on one core | 21 | 12 | 10 | 25 | 20 | 14 | 19 | 18 | 16 | 90 | 30 |
| Either of two names in the tree | 21 | 12 | 10 | 25 | 21 | 30 | 26 | 51 | 12 | 100 | 30 |
| The same, upper or lower case | 24 | 13 | 10 | 28 | 20 | 30 | 32 | 61 | 14 | 95 | 30 |
| A common word in the tree | 109 | 12 | 10 | 48 | 26 | 40 | 41 | 27 | 43 | 125 | 225 |
| A pattern without any fixed text in the tree | 22 | 12 | 10 | 27 | 18 | 32 | 33 | 53 | 13 | 98 | 30 |
| A word with an umlaut in the tree | 18 | 13 | 10 | 26 | 19 | 30 | 18 | 25 | 18 | 91 | 30 |
| A pattern for words with an umlaut | 25 | 13 | 10 | 28 | 21 | 36 | 26 | 62 | 12 | 90 | 31 |
| Only in `*.cc` files | 11 | 4.1 | 4.0 | 6.4 | 9.0 | 9.6 | 21 | 14 | 14 | 30 | 22 |
| Search a large log | 5.8 | 2.6 | 2.7 | 362 | 7.2 | 6.5 | 360 | 359 | 5.9 | 362 |  |
| A common word in a large log | 9.6 | 2.5 | 2.7 | 362 | 7.1 | 6.4 | 361 | 360 | 11 | 368 |  |
| Either of two words in a large log | 7.4 | 2.6 | 2.7 | 362 | 7.4 | 6.8 | 360 | 359 | 5.5 | 362 |  |
| Only the matching parts, from a large log | 7.4 | 2.4 | 2.7 | 362 | 7.6 | 6.5 | 361 | 360 | 11 | 363 |  |
| program on disk (MB) | 2.1 | 0.2 | 0.2 | 5.2 | 3.9 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.0 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 120 files | **1.50** | 3.48 | 3.27 | 10.4 | 3.43 | 12.3 | 3.03 | 9.27 | 2.0x faster, bfd |
| Find among 8,000 files | 11.1 | 14.3 | 16.1 | 20.4 | 19.5 | 16.8 | **9.52** | 10.4 | 1.2x slower, bfd |
| Find files by name in a source tree | 30.2 | 109 | 115 | 88.6 | 172 | 69.2 | **20.9** | 30.5 | 1.4x slower, bfd |
| The same in one folder, not read since the start | 73.7 | 142 | 143 | 141 | 123 | 66.5 | **60.5** | 83.0 | 1.2x slower, bfd |
| Find by name on one core | 51.5 | 94.1 | 88.8 | 82.5 | 211 | 97.3 | **49.6** | 58.8 | the same, bfd |
| List every file of the tree | **46.0** | 116 | 109 | 81.7 | 216 | 106 | 49.8 | 58.0 | 1.1x faster, bfd |
| Find large files | **62.2** | 161 | 158 | 154 | 222 |  |  |  | 2.5x faster, bfs |
| List folders two levels deep | **1.92** | 3.76 | 3.40 | 9.39 | 4.57 | 9.09 | 2.78 | 6.28 | 1.4x faster, bfd |

| find, peak MiB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 120 files | 0.6 | 2.7 | 3.0 | 3.5 | 3.5 | 4.2 | 4.1 | 14 |
| Find among 8,000 files | 1.4 | 2.7 | 3.3 | 4.5 | 3.5 | 5.4 | 4.8 | 15 |
| Find files by name in a source tree | 6.3 | 4.3 | 4.8 | 8.6 | 3.8 | 11 | 4.8 | 17 |
| The same in one folder, not read since the start | 1.4 | 2.8 | 3.2 | 3.7 | 3.7 | 4.6 | 4.6 | 15 |
| Find by name on one core | 6.1 | 4.2 | 4.7 | 8.6 | 3.7 | 12 | 4.9 | 17 |
| List every file of the tree | 8.4 | 4.1 | 4.6 | 8.4 | 3.5 | 12 | 4.8 | 16 |
| Find large files | 5.0 | 4.2 | 4.7 | 16 | 4.1 |  |  |  |
| List folders two levels deep | 0.9 | 2.5 | 3.1 | 3.4 | 3.4 | 4.7 | 4.2 | 12 |
| program on disk (MB) | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /second -->

## How it was measured

On December 24, 2026, on a virtual machine with 16 cores of an AMD EPYC and 32 GB, shared with others, Ubuntu 24.04. All programs took turns in each test, and their output was read through a pipe. Each test ran 5 to 200 times. A program more than 10 times slower than the fastest, and above half a second, ran only twice. "Cold" tests emptied the system's file cache before each run.

brep was commit 98fb6c2, built with Blood 0.0.22, like bgrep and bfd.

The machine was busy with other people's work, so small jobs took two to three times as long as on a quiet one. The build before, commit 0bb010c, gave 42 fastest, 9 tied and 5 behind on the same machine earlier that day. Timed in turn on 4 cores, with three copies of each and six of these tests, the two are within 4% of each other. So these counts move with the machine's load: near ties fall one way or the other.

Against: GNU grep 3.11 and findutils 4.9 as the system ships them, the newest GNU grep 3.12 and findutils 4.11, ripgrep 16.0.0, ugrep 7.8.5, bgrep 0.1.9 and bfd 0.1.5 from Blood, The Silver Searcher (ag) 2.2.0, krep 4.0.0, sift of June 2026, `git grep --no-index` 2.43, fastripgrep (frg) 0.3.0 without its index, fd 10.5.2, bfs 4.1.7, fdf 0.9.8 and uutils' find 0.11.0. Each was told to search everything, hidden and ignored files too, as grep and find do. Left out: tools that need an index first, such as zoekt, and hypergrep, which didn't build.

What to know when reading them:

- Tests with many threads are noisy. The same program can take twice as long a minute later, so differences below 10% may turn around in the next run.
- An empty field means that the program can't do that test in this form.
- brep pays for its speed in large trees with memory: finished output waits for its turn. With very many matches that was 131 MB, where bgrep took 19 and GNU grep 4.
- The size on disk doesn't include shared libraries. brep, ripgrep and fd need none.

[`test/opponents.sh`](../test/opponents.sh) fetches the others, and this measures it all again and draws the picture:

```sh
export OPP=~/opp/bin TREES=~/trees BIN=$PWD/dist/linux-x86_64
uv run test/climb.py /tmp/first && uv run test/climb.py --second /tmp/second && uv run docs/draw.py /tmp/first.json /tmp/second.json
```
