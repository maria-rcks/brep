# Numbers

<!-- count -->
Fastest in 42 of 56 tests, tied in 9, behind in 5.
<!-- /count -->

Medians in milliseconds. Bold is the fastest. Brackets mean that the program found something else than GNU, so it doesn't count. "Tied" is less than 5% apart. The count takes both sets of tests together.

## First set

A Linux source tree (7.4: 97,000 files, 1.8 GB), 24,000 made-up files, and a made-up log of 1.1 GB, on 16 cores.

<!-- first -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.80** | 1.55 | 1.54 | 2.18 | 1.79 | 3.80 | (5.71) | 1.03 | 6.40 | 5.43 |  | 1.3x faster, krep |
| Two words in an 80 KB file | **1.00** | 1.89 | 1.84 | 2.42 | 2.24 | 3.89 | (6.24) | 1.38 | 10.2 | 7.08 |  | 1.4x faster, krep |
| Search what comes through a pipe | **1.06** | 1.71 | 1.68 | 2.36 | 2.05 | 3.89 | 4.57 | 1.32 | 6.44 |  |  | 1.2x faster, krep |
| Search a folder of 40 files | **1.51** | 2.10 | 2.09 | 9.67 | 6.36 | 9.44 | 9.93 | 3.97 | 9.23 | 9.10 | 2.81 | 1.4x faster, GNU, newest |
| Search thousands of small files | **17.3** | 128 | 130 | 45.1 | 36.3 | 63.4 | 402 | 139 | 88.0 | 275 | 326 | 2.1x faster, bgrep |
| A pattern without any fixed text in them | **38.6** | 197 | 199 | 97.0 | 56.8 | 96.3 | 482 | 298 | 365 | 391 | 700 | 1.5x faster, bgrep |
| A rare name in a whole source tree | **153** | 1,433 | 1,475 | 339 | 180 | 274 | 2,321 | 1,989 | 671 | 1,994 | 2,170 | 1.2x faster, bgrep |
| The same in one folder, not read since the start | **91.2** | 1,015 | 1,046 | 145 | 149 | 170 | 320 | 272 | 166 | 206 | 1,084 | 1.6x faster, ripgrep |
| A rare name in the tree, on one core | 603 | 1,312 | 1,363 | 797 | **580** | 1,015 | 1,781 | 799 | 1,913 | 1,408 | 1,989 | the same, bgrep |
| Either of two names in the tree | **85.1** | 3,281 | 3,393 | 206 | 168 | 248 | 3,319 | 6,554 | 10,064 | 2,285 | 5,165 | 2.0x faster, bgrep |
| The same, upper or lower case | **96.7** | 3,688 | 4,021 | 228 | 165 | 261 | 3,025 | 10,292 | 9,107 | 2,715 | 28,138 | 1.7x faster, bgrep |
| A common word in the tree | **192** | 2,354 | 2,341 | 656 | 382 | 988 | 4,545 | 2,403 | 7,593 | 2,043 | 3,995 | 2.0x faster, bgrep |
| A pattern without any fixed text in the tree | **134** | 5,684 | 5,607 | 387 | 188 | 283 | 2,297 | 12,969 | 5,797 | 5,798 | 40,421 | 1.4x faster, bgrep |
| A word with an umlaut in the tree | **102** | 1,660 | 1,683 | 325 | 225 | 352 | 2,633 | 1,777 | 677 | 1,838 | 1,836 | 2.2x faster, bgrep |
| A pattern for words with an umlaut | **87.0** | 1,943 | 1,984 | 240 | 172 | (787) | (2,668) | (3,826) | (3,920) | 2,794 | 50,412 | 2.0x faster, bgrep |
| Only in header files | **81.3** | 475 | 479 | 159 | 106 | 237 | 777 | 622 | 409 | 763 | 1,150 | 1.3x faster, bgrep |
| Search a large log | **29.9** | 841 | 869 | 102 | 96.5 | 216 | (1,838) | 234 | 852 | 1,312 |  | 3.2x faster, bgrep |
| A common word in a large log | **80.8** | 1,080 | 1,122 | 225 | 457 | 294 | (2,547) | 336 | 3,027 | 1,522 |  | 2.8x faster, ripgrep |
| Either of two words in a large log | **22.9** | 2,112 | 2,102 | 149 | 102 | 249 | (2,768) | 3,628 | 54,388 | 21,865 |  | 4.5x faster, bgrep |
| Only the matching parts, from a large log | **47.7** | 1,288 | 1,396 | 189 | 249 | 299 | 2,987 | (4,227) | (2,243) | 17,459 |  | 4.0x faster, ripgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.3 | 2.5 | 2.5 | 4.3 | 5.5 | 6.4 | 4.0 | 1.9 | 9.3 | 5.2 |  |
| Two words in an 80 KB file | 1.8 | 2.6 | 2.6 | 4.3 | 5.9 | 6.7 | 4.0 | 2.0 | 9.0 | 4.9 |  |
| Search what comes through a pipe | 1.3 | 2.3 | 2.3 | 4.4 | 5.4 | 6.3 | 3.9 | 1.6 | 9.5 |  |  |
| Search a folder of 40 files | 2.4 | 2.5 | 2.4 | 6.3 | 5.9 | 6.9 | 4.0 | 2.1 | 7.0 | 5.1 | 5.5 |
| Search thousands of small files | 6.3 | 2.6 | 2.5 | 8.2 | 8.0 | 7.8 | 4.1 | 2.1 | 29 | 6.4 | 8.2 |
| A pattern without any fixed text in them | 6.8 | 2.4 | 2.4 | 8.4 | 8.8 | 7.8 | 4.5 | 2.0 | 23 | 5.8 | 8.3 |
| A rare name in a whole source tree | 34 | 3.5 | 3.3 | 15 | 16 | 14 | 64 | 44 | 41 | 144 | 31 |
| The same in one folder, not read since the start | 9.3 | 2.5 | 2.5 | 7.1 | 11 | 9.2 | 4.0 | 3.1 | 20 | 9.9 | 7.1 |
| A rare name in the tree, on one core | 35 | 3.5 | 3.3 | 14 | 19 | 6.4 | 44 | 58 | 36 | 138 | 31 |
| Either of two names in the tree | 34 | 3.6 | 3.4 | 14 | 20 | 15 | 71 | 102 | 26 | 148 | 31 |
| The same, upper or lower case | 38 | 3.7 | 3.4 | 14 | 19 | 13 | 63 | 101 | 29 | 154 | 31 |
| A common word in the tree | 131 | 3.4 | 3.3 | 15 | 20 | 19 | 65 | 63 | 27 | 146 | 309 |
| A pattern without any fixed text in the tree | 36 | 3.6 | 3.3 | 14 | 18 | 16 | 68 | 103 | 25 | 157 | 31 |
| A word with an umlaut in the tree | 35 | 3.6 | 3.3 | 14 | 21 | 12 | 57 | 45 | 44 | 141 | 31 |
| A pattern for words with an umlaut | 50 | 3.6 | 3.4 | 14 | 22 | 29 | 68 | 101 | 26 | 165 | 31 |
| Only in header files | 36 | 3.0 | 3.0 | 10 | 14 | 9.9 | 55 | 66 | 31 | 130 | 31 |
| Search a large log | 17 | 2.6 | 2.6 | 1076 | 7.3 | 6.4 | 1074 | 1074 | 8.8 | 1077 |  |
| A common word in a large log | 39 | 2.5 | 2.7 | 1076 | 7.2 | 6.4 | 1077 | 1076 | 11 | 1092 |  |
| Either of two words in a large log | 15 | 2.6 | 2.7 | 1076 | 7.3 | 6.8 | 1075 | 1074 | 9.0 | 1076 |  |
| Only the matching parts, from a large log | 22 | 2.4 | 2.7 | 1076 | 7.7 | 6.5 | 1076 | 1074 | 13 | 1078 |  |
| the program on disk | 2.2 | 0.2 | 0.2 | 5.2 | 3.9 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.0 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.84** | 1.95 | 1.98 | 6.22 | 1.94 | 12.0 | 1.78 | 10.4 | 2.1x faster, bfd |
| Find among thousands of files | **5.98** | 21.7 | 21.2 | 21.7 | 34.2 | 32.6 | 8.05 | 11.3 | 1.3x faster, bfd |
| Find files by name in a source tree | **18.2** | 129 | 133 | 98.2 | 203 | 71.8 | 24.1 | 25.5 | 1.3x faster, bfd |
| The same in one folder, not read since the start | **20.3** | 74.8 | 80.2 | 81.1 | 69.1 | 50.4 | 30.4 | 50.4 | 1.5x faster, bfd |
| Find by name on one core | **53.7** | 108 | 114 | 91.6 | 252 | 117 | 55.8 | 63.1 | the same, bfd |
| List every file of the tree | **15.0** | 93.1 | 92.2 | 52.2 | 220 | 55.2 | 19.8 | 16.1 | 1.1x faster, fdf |
| Find large files | **29.7** | 212 | 212 | 146 | 256 |  |  |  | 4.9x faster, bfs |
| List folders two levels deep | 5.02 | **4.33** | 4.72 | 8.41 | 8.11 | 13.5 | 4.76 | 11.1 | 1.2x slower, GNU |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.6 | 2.6 | 3.2 | 3.4 | 3.6 | 5.4 | 4.0 | 18 |
| Find among thousands of files | 1.9 | 2.7 | 3.3 | 4.4 | 3.5 | 10 | 5.2 | 27 |
| Find files by name in a source tree | 7.8 | 3.0 | 3.5 | 8.4 | 3.8 | 18 | 6.8 | 33 |
| The same in one folder, not read since the start | 1.6 | 2.8 | 3.3 | 3.5 | 3.6 | 6.9 | 4.8 | 21 |
| Find by name on one core | 7.9 | 3.1 | 3.6 | 8.5 | 3.8 | 18 | 6.8 | 33 |
| List every file of the tree | 12 | 3.0 | 3.4 | 8.4 | 3.6 | 18 | 6.9 | 32 |
| Find large files | 5.8 | 2.9 | 3.4 | 19 | 4.1 |  |  |  |
| List folders two levels deep | 1.1 | 2.6 | 3.1 | 3.4 | 3.4 | 6.6 | 4.3 | 14 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /first -->

## Second set

The Node.js source tree and other made-up files, on 4 cores. It isn't looked at while making brep faster, so it shows whether a gain is real.

<!-- second -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.74** | 1.51 | 1.48 | 2.44 | 1.85 | 3.86 | (6.34) | 1.05 | 3.63 | 4.26 |  | 1.4x faster, krep |
| Two words in an 80 KB file | **1.14** | 2.21 | 2.21 | 2.65 | 2.30 | 4.13 | (6.97) | 1.95 | 16.1 | 9.17 |  | 1.7x faster, krep |
| Search what comes through a pipe | **1.17** | 1.64 | 1.62 | 2.62 | 1.94 | 3.80 | 4.41 | 1.44 | 3.47 |  |  | 1.2x faster, krep |
| Search a folder of 40 files | 2.78 | 2.48 | **2.47** | 4.81 | 3.54 | 7.35 | 7.94 | 2.50 | 4.06 | 4.34 | 3.72 | 1.1x slower, GNU, newest |
| Search thousands of small files | **15.0** | 59.0 | 60.5 | 23.3 | 16.1 | 27.2 | 137 | 40.5 | 60.1 | 58.8 | 115 | 1.1x faster, bgrep |
| A pattern without any fixed text in them | **18.6** | 121 | 123 | 27.9 | 18.9 | 30.4 | 174 | 89.0 | 207 | 57.9 | 218 | the same, bgrep |
| A rare name in a whole source tree | **105** | 639 | 659 | 158 | 116 | 198 | 1,124 | 551 | 374 | 558 | 1,145 | 1.1x faster, bgrep |
| The same in one folder, not read since the start | **182** | 1,533 | 1,461 | 579 | 451 | 259 | 520 | 521 | 565 | 313 | 1,508 | 1.4x faster, ugrep |
| A rare name in the tree, on one core | **379** | 703 | 730 | 563 | 385 | 617 | 1,335 | 498 | 946 | 927 | 1,337 | the same, bgrep |
| Either of two names in the tree | **122** | 1,145 | 1,196 | 178 | 128 | 179 | 1,494 | 1,878 | 12,654 | 935 | 2,736 | the same, bgrep |
| The same, upper or lower case | **127** | 1,376 | 1,388 | 167 | 132 | 171 | 1,035 | 2,784 | 11,144 | 2,915 | 11,441 | the same, bgrep |
| A common word in the tree | **170** | 1,382 | 1,335 | (396) | (219) | (911) | (3,532) | 1,018 | (5,067) | (990) | (2,696) | 6.0x faster, krep |
| A pattern without any fixed text in the tree | **130** | 1,621 | 1,638 | 315 | 150 | 211 | 1,099 | 3,543 | 7,360 | 5,482 | 14,901 | 1.2x faster, bgrep |
| A word with an umlaut in the tree | **98.9** | 923 | 963 | 142 | 107 | 128 | 935 | 281 | 351 | 366 | 969 | 1.1x faster, bgrep |
| A pattern for words with an umlaut | 134 | 1,378 | 1,433 | 174 | **125** | 196 | (1,087) | (1,824) | (5,395) | 3,243 | (25,725) | 1.1x slower, bgrep |
| Only in header files | 23.8 | 136 | 141 | 46.5 | **23.0** | 69.5 | 123 | 87.3 | 96.7 | 87.9 | 435 | the same, bgrep |
| Search a large log | **16.8** | 265 | 276 | 29.2 | 20.7 | 72.7 | (463) | 96.9 | 254 | 426 |  | 1.2x faster, bgrep |
| A common word in a large log | **22.7** | 307 | 292 | 59.4 | 50.9 | 76.1 | (595) | 107 | 721 | 478 |  | 2.2x faster, bgrep |
| Either of two words in a large log | **20.8** | 689 | 718 | 46.3 | 30.9 | 83.9 | (779) | 1,169 | 15,316 | 6,198 |  | 1.5x faster, bgrep |
| Only the matching parts, from a large log | **28.9** | 398 | 416 | 67.3 | 60.1 | 94.5 | 941 | (1,335) | (654) | 5,168 |  | 2.1x faster, bgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.4 | 2.5 | 2.4 | 4.3 | 5.5 | 6.4 | 4.0 | 1.8 | 5.4 | 5.2 |  |
| Two words in an 80 KB file | 1.9 | 2.6 | 2.6 | 4.5 | 6.1 | 6.8 | 4.1 | 2.1 | 5.8 | 5.0 |  |
| Search what comes through a pipe | 1.5 | 2.5 | 2.5 | 4.3 | 5.4 | 6.3 | 4.0 | 1.6 | 5.9 |  |  |
| Search a folder of 40 files | 2.6 | 2.4 | 2.4 | 5.1 | 5.9 | 6.8 | 4.0 | 2.1 | 6.2 | 5.7 | 5.3 |
| Search thousands of small files | 3.6 | 2.5 | 2.5 | 5.2 | 6.4 | 7.0 | 4.0 | 2.1 | 13 | 6.1 | 6.1 |
| A pattern without any fixed text in them | 3.8 | 2.4 | 2.4 | 5.3 | 6.8 | 7.1 | 4.0 | 2.1 | 11 | 5.2 | 6.2 |
| A rare name in a whole source tree | 17 | 12 | 10 | 28 | 20 | 33 | 24 | 26 | 17 | 94 | 30 |
| The same in one folder, not read since the start | 5.9 | 2.6 | 2.7 | 5.9 | 7.4 | 9.8 | 4.0 | 3.9 | 12 | 12 | 7.2 |
| A rare name in the tree, on one core | 19 | 12 | 10 | 26 | 21 | 14 | 31 | 22 | 18 | 94 | 30 |
| Either of two names in the tree | 19 | 12 | 10 | 28 | 20 | 30 | 28 | 64 | 12 | 93 | 30 |
| The same, upper or lower case | 21 | 13 | 10 | 27 | 18 | 29 | 28 | 57 | 13 | 93 | 30 |
| A common word in the tree | 103 | 12 | 10 | 46 | 27 | 38 | 32 | 27 | 40 | 125 | 225 |
| A pattern without any fixed text in the tree | 20 | 12 | 10 | 27 | 20 | 31 | 24 | 52 | 13 | 98 | 30 |
| A word with an umlaut in the tree | 19 | 12 | 10 | 26 | 18 | 30 | 23 | 26 | 16 | 92 | 30 |
| A pattern for words with an umlaut | 22 | 13 | 10 | 28 | 20 | 34 | 33 | 57 | 13 | 95 | 31 |
| Only in header files | 9.5 | 4.1 | 4.1 | 6.4 | 8.9 | 9.8 | 15 | 14 | 14 | 30 | 22 |
| Search a large log | 5.9 | 2.6 | 2.7 | 362 | 6.8 | 6.4 | 360 | 359 | 5.9 | 362 |  |
| A common word in a large log | 9.2 | 2.6 | 2.7 | 362 | 7.3 | 6.5 | 361 | 360 | 11 | 368 |  |
| Either of two words in a large log | 6.5 | 2.6 | 2.7 | 362 | 7.2 | 6.8 | 360 | 359 | 5.7 | 362 |  |
| Only the matching parts, from a large log | 7.4 | 2.4 | 2.7 | 362 | 7.7 | 6.5 | 361 | 360 | 10 | 362 |  |
| the program on disk | 2.2 | 0.2 | 0.2 | 5.2 | 3.9 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.0 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.55** | 1.48 | 1.46 | 2.81 | 1.41 | 3.55 | 1.29 | 3.14 | 2.3x faster, bfd |
| Find among thousands of files | **3.06** | 9.52 | 8.42 | 7.05 | 11.4 | 8.78 | 3.87 | 4.60 | 1.3x faster, bfd |
| Find files by name in a source tree | **14.4** | 71.5 | 78.4 | 34.2 | 125 | 45.4 | 15.0 | 17.6 | the same, bfd |
| The same in one folder, not read since the start | 38.9 | 102 | 114 | 123 | 95.5 | **36.9** | 51.0 | 56.3 | 1.1x slower, fd |
| Find by name on one core | 42.6 | 82.7 | 76.9 | 63.6 | 164 | 77.0 | **37.2** | 44.9 | 1.1x slower, bfd |
| List every file of the tree | **16.9** | 67.7 | 66.0 | 32.1 | 155 | 50.8 | 18.2 | 17.4 | the same, fdf |
| Find large files | **36.3** | 136 | 140 | 89.1 | 159 |  |  |  | 2.5x faster, bfs |
| List folders two levels deep | **1.20** | 2.23 | 2.22 | 3.45 | 2.87 | 4.80 | 1.78 | 3.19 | 1.5x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.6 | 2.7 | 3.1 | 3.5 | 3.5 | 4.1 | 4.0 | 15 |
| Find among thousands of files | 1.4 | 2.8 | 3.3 | 4.5 | 3.5 | 5.6 | 4.8 | 15 |
| Find files by name in a source tree | 6.4 | 4.4 | 4.7 | 8.6 | 3.7 | 12 | 4.6 | 17 |
| The same in one folder, not read since the start | 1.5 | 2.8 | 3.1 | 3.8 | 3.7 | 4.7 | 4.6 | 17 |
| Find by name on one core | 6.1 | 4.2 | 4.8 | 8.7 | 3.8 | 12 | 4.8 | 19 |
| List every file of the tree | 8.5 | 4.1 | 4.6 | 8.4 | 3.6 | 12 | 4.9 | 16 |
| Find large files | 5.4 | 4.1 | 4.6 | 16 | 4.2 |  |  |  |
| List folders two levels deep | 0.8 | 2.6 | 3.1 | 3.3 | 3.4 | 4.7 | 4.3 | 14 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /second -->

## How it was measured

On December 24, 2026, on a virtual machine with 16 cores of an AMD EPYC and 32 GB, shared with others, Ubuntu 24.04. All programs took turns in each test, and their output was read through a pipe. Each test ran 5 to 200 times. A program more than 10 times slower than the fastest, and above half a second, ran only twice. "Cold" tests emptied the system's file cache before each run.

brep was commit 0bb010c, built with Blood 0.0.22, like bgrep and bfd.

The machine was busy with other people's work, so small jobs took two to three times as long as on a quiet one. An earlier build, commit 399da96, gave 47 fastest, 6 tied and 3 behind on another machine. Timed in turn with this one on this machine, in 20 tests, it was between 6% faster and 3% slower. So most of the difference comes from the machine.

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
