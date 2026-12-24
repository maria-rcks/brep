# Numbers

<!-- count -->
Fastest in 50 of 56 tests, tied in 6, behind in 0.
<!-- /count -->

Medians in milliseconds. Bold is the fastest. Brackets mean that the program found something else than GNU, so it doesn't count. "Tied" is less than 5% apart. The count takes both sets of tests together.

## First set

A Linux source tree (7.4: 97,000 files, 1.8 GB), 24,000 made-up files, and a made-up log of 1.1 GB, on 16 cores.

<!-- first -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.29** | 0.62 | 0.60 | 1.21 | 0.78 | 1.80 | (2.00) | 0.38 | 2.38 | 1.55 |  | 1.3x faster, krep |
| Two words in an 80 KB file | **0.37** | 0.79 | 0.78 | 1.33 | 0.99 | 1.94 | (2.27) | 0.54 | 3.79 | 2.35 |  | 1.5x faster, krep |
| Search what comes through a pipe | **0.40** | 0.67 | 0.67 | 1.27 | 0.82 | 1.80 | 1.67 | 0.46 | 2.43 |  |  | 1.1x faster, krep |
| Search a folder of 40 files | **0.43** | 0.76 | 0.74 | 3.15 | 1.49 | 2.55 | 2.64 | 0.83 | 2.40 | 1.81 | 1.26 | 1.7x faster, GNU, newest |
| Search thousands of small files | **8.11** | 69.0 | 70.2 | 60.1 | 47.1 | 56.7 | 288 | 50.4 | 41.1 | 154 | 158 | 5.1x faster, sift |
| A pattern without any fixed text in them | **8.52** | 118 | 118 | 56.1 | 41.3 | 53.7 | 290 | 52.2 | 56.5 | 157 | 320 | 4.9x faster, bgrep |
| A rare name in a whole source tree | **45.0** | 963 | 967 | 200 | 178 | 208 | 1,192 | 260 | 186 | 680 | 1,012 | 3.9x faster, bgrep |
| The same in one folder, not read since the start | **35.2** | 426 | 393 | 65.6 | 47.5 | 63.9 | 114 | 80.5 | 54.7 | 98.9 | 396 | 1.3x faster, bgrep |
| A rare name in the tree, on one core | **334** | 946 | 967 | 456 | 339 | 609 | 1,160 | 486 | 1,032 | 776 | 1,013 | the same, bgrep |
| Either of two names in the tree | **49.4** | 2,235 | 2,277 | 222 | 180 | 226 | 1,294 | 2,593 | 4,026 | 707 | 2,568 | 3.6x faster, bgrep |
| The same, upper or lower case | **49.8** | 2,608 | 2,620 | 208 | 182 | 205 | 1,257 | 4,554 | 3,883 | 1,068 | 9,386 | 3.6x faster, bgrep |
| A common word in the tree | **83.0** | 1,501 | 1,508 | 173 | 161 | 293 | 2,137 | 825 | 4,247 | 917 | 2,276 | 1.9x faster, bgrep |
| A pattern without any fixed text in the tree | **71.1** | 3,623 | 3,686 | 246 | 190 | 220 | 1,350 | 6,631 | 3,004 | 2,906 | 20,938 | 2.7x faster, bgrep |
| A word with an umlaut in the tree | **45.4** | 1,140 | 1,160 | 239 | 200 | 209 | 1,215 | 259 | 176 | 705 | 899 | 3.9x faster, sift |
| A pattern for words with an umlaut | **52.7** | 1,362 | 1,359 | 207 | 190 | (415) | (1,310) | (1,189) | (1,982) | 1,115 | 20,494 | 3.6x faster, bgrep |
| Only in header files | **22.6** | 301 | 303 | 56.7 | 68.0 | 72.9 | 327 | 128 | 107 | 255 | 621 | 2.5x faster, ripgrep |
| Search a large log | **15.9** | 633 | 630 | 88.6 | 31.2 | 120 | (951) | 194 | 515 | 697 |  | 2.0x faster, bgrep |
| A common word in a large log | **20.9** | 679 | 680 | 144 | 79.2 | 128 | (1,254) | 225 | 1,152 | 805 |  | 3.8x faster, bgrep |
| Either of two words in a large log | **19.5** | 1,549 | 1,546 | 125 | 51.7 | 154 | (1,444) | 2,078 | 22,749 | 10,520 |  | 2.7x faster, bgrep |
| Only the matching parts, from a large log | **18.8** | 862 | 861 | 139 | 96.6 | 165 | 1,599 | (2,177) | (1,133) | 8,536 |  | 5.1x faster, bgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.2 | 2.4 | 2.4 | 4.0 | 5.1 | 6.2 | 3.9 | 1.8 | 9.6 | 5.0 |  |
| Two words in an 80 KB file | 1.5 | 2.5 | 2.5 | 4.1 | 5.8 | 6.6 | 3.8 | 2.0 | 9.0 | 4.4 |  |
| Search what comes through a pipe | 1.3 | 2.3 | 2.3 | 4.2 | 5.3 | 6.2 | 3.8 | 1.6 | 8.3 |  |  |
| Search a folder of 40 files | 1.5 | 2.4 | 2.4 | 5.9 | 5.9 | 6.7 | 3.8 | 2.1 | 6.8 | 4.9 | 5.4 |
| Search thousands of small files | 6.1 | 2.5 | 2.5 | 8.1 | 7.8 | 8.3 | 4.0 | 2.0 | 20 | 6.0 | 7.8 |
| A pattern without any fixed text in them | 6.8 | 2.4 | 2.4 | 8.1 | 8.3 | 8.1 | 4.3 | 2.0 | 20 | 5.6 | 7.8 |
| A rare name in a whole source tree | 35 | 3.5 | 3.2 | 13 | 15 | 16 | 61 | 70 | 26 | 136 | 31 |
| The same in one folder, not read since the start | 11 | 2.4 | 2.5 | 7.0 | 11 | 9.0 | 3.8 | 3.1 | 21 | 9.9 | 6.9 |
| A rare name in the tree, on one core | 34 | 3.4 | 3.2 | 13 | 14 | 6.2 | 60 | 69 | 32 | 141 | 31 |
| Either of two names in the tree | 36 | 3.6 | 3.3 | 13 | 14 | 17 | 65 | 98 | 25 | 140 | 31 |
| The same, upper or lower case | 36 | 3.7 | 3.5 | 14 | 15 | 17 | 69 | 100 | 28 | 151 | 31 |
| A common word in the tree | 130 | 3.5 | 3.3 | 15 | 18 | 18 | 60 | 63 | 25 | 146 | 309 |
| A pattern without any fixed text in the tree | 36 | 3.6 | 3.2 | 13 | 15 | 17 | 69 | 102 | 25 | 153 | 31 |
| A word with an umlaut in the tree | 32 | 3.4 | 3.3 | 13 | 14 | 17 | 59 | 64 | 25 | 139 | 31 |
| A pattern for words with an umlaut | 46 | 3.5 | 3.2 | 14 | 15 | 28 | 68 | 98 | 25 | 159 | 31 |
| Only in header files | 33 | 3.0 | 3.0 | 10 | 14 | 10 | 51 | 62 | 25 | 137 | 31 |
| Search a large log | 16 | 2.5 | 2.6 | 1076 | 6.8 | 6.3 | 1074 | 1074 | 7.3 | 1076 |  |
| A common word in a large log | 39 | 2.4 | 2.7 | 1076 | 7.3 | 6.2 | 1077 | 1076 | 10 | 1092 |  |
| Either of two words in a large log | 16 | 2.5 | 2.6 | 1076 | 7.2 | 6.5 | 1075 | 1074 | 8.3 | 1076 |  |
| Only the matching parts, from a large log | 20 | 2.4 | 2.5 | 1076 | 7.4 | 6.3 | 1076 | 1075 | 11 | 1078 |  |
| the program on disk | 2.1 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.24** | 0.68 | 0.72 | 1.62 | 0.66 | 2.93 | 0.61 | 2.11 | 2.5x faster, bfd |
| Find among thousands of files | **2.19** | 9.35 | 9.72 | 6.79 | 14.9 | 6.97 | 2.64 | 3.58 | 1.2x faster, bfd |
| Find files by name in a source tree | **6.99** | 63.9 | 65.1 | 31.6 | 109 | 19.8 | 10.8 | 11.5 | 1.5x faster, bfd |
| The same in one folder, not read since the start | **7.91** | 25.3 | 22.5 | 21.6 | 23.6 | 17.0 | 13.1 | 16.1 | 1.7x faster, bfd |
| Find by name on one core | 35.2 | 69.5 | 67.9 | 54.1 | 148 | 72.2 | **34.4** | 42.4 | the same, bfd |
| List every file of the tree | **8.36** | 58.1 | 56.1 | 26.8 | 143 | 20.1 | 10.1 | 10.4 | 1.2x faster, bfd |
| Find large files | **18.8** | 141 | 140 | 58.6 | 160 |  |  |  | 3.1x faster, bfs |
| List folders two levels deep | **1.11** | 1.97 | 1.90 | 2.21 | 3.17 | 5.57 | 1.42 | 2.41 | 1.3x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.7 | 2.6 | 3.1 | 3.3 | 3.5 | 5.3 | 3.8 | 16 |
| Find among thousands of files | 2.0 | 2.8 | 3.2 | 4.3 | 3.4 | 11 | 6.2 | 27 |
| Find files by name in a source tree | 8.1 | 3.1 | 3.5 | 8.1 | 3.7 | 16 | 6.8 | 35 |
| The same in one folder, not read since the start | 2.0 | 2.7 | 3.2 | 3.4 | 3.4 | 7.4 | 4.9 | 27 |
| Find by name on one core | 8.0 | 3.0 | 3.5 | 8.2 | 3.6 | 16 | 6.3 | 35 |
| List every file of the tree | 11 | 2.9 | 3.4 | 8.4 | 3.4 | 17 | 7.0 | 30 |
| Find large files | 5.9 | 2.9 | 3.3 | 19 | 4.0 |  |  |  |
| List folders two levels deep | 0.8 | 2.4 | 3.0 | 3.3 | 3.3 | 7.0 | 4.6 | 24 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /first -->

## Second set

The Node.js source tree and other made-up files, on 4 cores. It isn't looked at while making brep faster, so it shows whether a gain is real.

<!-- second -->
| grep, ms | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | **0.24** | 0.56 | 0.54 | 1.07 | 0.67 | 1.53 | (1.79) | 0.33 | 1.27 | 1.34 |  | 1.4x faster, krep |
| Two words in an 80 KB file | **0.41** | 0.98 | 0.99 | 1.30 | 0.97 | 1.86 | (2.30) | 0.79 | 5.81 | 3.52 |  | 2.0x faster, krep |
| Search what comes through a pipe | **0.43** | 0.71 | 0.74 | 1.16 | 0.78 | 1.63 | 1.75 | 0.52 | 1.45 |  |  | 1.2x faster, krep |
| Search a folder of 40 files | **0.53** | 1.13 | 1.13 | 2.88 | 1.61 | 3.03 | 3.52 | 0.99 | 1.89 | 1.96 | 1.71 | 1.9x faster, krep |
| Search thousands of small files | **7.28** | 34.2 | 34.0 | 13.5 | 9.49 | 21.4 | 100 | 20.1 | 28.2 | 41.9 | 54.7 | 1.3x faster, bgrep |
| A pattern without any fixed text in them | **8.93** | 85.2 | 84.9 | 16.3 | 10.7 | 22.5 | 100 | 27.8 | 98.0 | 41.3 | 115 | 1.2x faster, bgrep |
| A rare name in a whole source tree | **67.8** | 451 | 457 | 89.5 | 75.5 | 123 | 692 | 193 | 212 | 358 | 606 | 1.1x faster, bgrep |
| The same in one folder, not read since the start | **67.4** | 613 | 601 | 199 | 164 | 84.0 | 146 | 117 | 161 | 127 | 622 | 1.2x faster, ugrep |
| A rare name in the tree, on one core | **197** | 442 | 453 | 273 | 208 | 298 | 669 | 247 | 428 | 453 | 600 | 1.1x faster, bgrep |
| Either of two names in the tree | **64.1** | 790 | 826 | 97.8 | 76.0 | 101 | 704 | 700 | 5,907 | 449 | 1,493 | 1.2x faster, bgrep |
| The same, upper or lower case | **67.0** | 861 | 877 | 105 | 86.9 | 122 | 715 | 1,315 | 5,313 | 1,487 | 5,434 | 1.3x faster, bgrep |
| A common word in the tree | **94.8** | 821 | 833 | (194) | (98.7) | (194) | (1,652) | 433 | (2,423) | (464) | (1,366) | 4.6x faster, krep |
| A pattern without any fixed text in the tree | **83.4** | 1,030 | 1,053 | 208 | 94.8 | 141 | 729 | 1,658 | 3,340 | 2,655 | 8,327 | 1.1x faster, bgrep |
| A word with an umlaut in the tree | **66.6** | 672 | 687 | 96.7 | 74.2 | 108 | 665 | 197 | 235 | 350 | 549 | 1.1x faster, bgrep |
| A pattern for words with an umlaut | **83.1** | 1,056 | 1,021 | 114 | 88.9 | 149 | (751) | (887) | (2,907) | 1,585 | (12,089) | 1.1x faster, bgrep |
| Only in header files | 17.5 | 96.1 | 96.4 | 30.5 | **16.9** | 39.9 | 80.1 | 53.2 | 65.7 | 59.8 | 282 | the same, bgrep |
| Search a large log | **10.6** | 211 | 210 | 32.2 | 12.0 | 41.7 | (324) | 77.4 | 174 | 231 |  | 1.1x faster, bgrep |
| A common word in a large log | **15.2** | 225 | 227 | 47.6 | 31.3 | 43.5 | (420) | 81.7 | 374 | 278 |  | 2.1x faster, bgrep |
| Either of two words in a large log | **14.3** | 531 | 528 | 47.0 | 19.6 | 54.8 | (484) | 718 | 7,595 | 3,563 |  | 1.4x faster, bgrep |
| Only the matching parts, from a large log | **16.4** | 282 | 292 | 48.4 | 39.9 | 56.9 | 549 | (734) | (375) | 2,889 |  | 2.4x faster, bgrep |

| grep, memory in MB | brep | GNU | GNU, newest | ripgrep | bgrep | ugrep | ag | krep | sift | git grep | frg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Search one small file | 1.2 | 2.4 | 2.4 | 4.0 | 5.1 | 6.2 | 3.9 | 1.8 | 5.3 | 4.9 |  |
| Two words in an 80 KB file | 1.7 | 2.5 | 2.5 | 4.2 | 6.1 | 6.5 | 3.9 | 2.1 | 5.7 | 4.6 |  |
| Search what comes through a pipe | 1.4 | 2.4 | 2.4 | 4.2 | 5.3 | 6.1 | 3.8 | 1.8 | 5.6 |  |  |
| Search a folder of 40 files | 1.5 | 2.4 | 2.4 | 4.9 | 5.7 | 6.8 | 3.8 | 2.0 | 6.1 | 5.2 | 5.4 |
| Search thousands of small files | 2.7 | 2.5 | 2.5 | 4.9 | 6.2 | 7.4 | 3.9 | 2.0 | 13 | 6.0 | 6.1 |
| A pattern without any fixed text in them | 3.8 | 2.4 | 2.4 | 5.0 | 6.6 | 7.1 | 3.9 | 2.1 | 11 | 5.0 | 6.2 |
| A rare name in a whole source tree | 17 | 12 | 10.0 | 24 | 17 | 34 | 24 | 26 | 18 | 96 | 30 |
| The same in one folder, not read since the start | 5.5 | 2.5 | 2.6 | 5.5 | 7.4 | 9.8 | 3.8 | 4.4 | 12 | 11 | 7.3 |
| A rare name in the tree, on one core | 19 | 12 | 10.0 | 27 | 20 | 14 | 22 | 26 | 17 | 94 | 30 |
| Either of two names in the tree | 21 | 12 | 10 | 25 | 20 | 34 | 31 | 55 | 12 | 96 | 30 |
| The same, upper or lower case | 22 | 12 | 10 | 26 | 19 | 34 | 29 | 50 | 13 | 85 | 30 |
| A common word in the tree | 95 | 12 | 10 | 38 | 26 | 40 | 32 | 28 | 42 | 126 | 225 |
| A pattern without any fixed text in the tree | 20 | 12 | 10 | 27 | 19 | 30 | 32 | 55 | 12 | 95 | 30 |
| A word with an umlaut in the tree | 18 | 12 | 10 | 26 | 17 | 33 | 22 | 26 | 14 | 94 | 30 |
| A pattern for words with an umlaut | 20 | 13 | 10 | 28 | 19 | 39 | 32 | 51 | 12 | 99 | 31 |
| Only in header files | 9.2 | 4.0 | 4.0 | 6.1 | 8.6 | 9.4 | 15 | 14 | 13 | 30 | 22 |
| Search a large log | 6.0 | 2.5 | 2.7 | 361 | 6.8 | 6.3 | 360 | 359 | 5.8 | 362 |  |
| A common word in a large log | 8.0 | 2.5 | 2.7 | 361 | 7.1 | 6.2 | 361 | 360 | 11 | 367 |  |
| Either of two words in a large log | 6.5 | 2.5 | 2.6 | 361 | 7.3 | 6.5 | 360 | 359 | 5.5 | 362 |  |
| Only the matching parts, from a large log | 6.2 | 2.4 | 2.7 | 361 | 7.6 | 6.3 | 361 | 360 | 11 | 362 |  |
| the program on disk | 2.1 | 0.2 | 0.2 | 5.2 | 4.0 | 1.5 | 0.3 | 0.1 | 4.9 | 4.1 | 6.1 |

| find, ms | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf | against the best other |
|---|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | **0.19** | 0.58 | 0.60 | 1.18 | 0.55 | 2.06 | 0.51 | 1.51 | 2.7x faster, bfd |
| Find among thousands of files | **1.38** | 4.20 | 4.20 | 3.57 | 5.47 | 5.17 | 1.76 | 2.42 | 1.3x faster, bfd |
| Find files by name in a source tree | **8.69** | 43.7 | 44.2 | 19.2 | 70.1 | 28.4 | 8.97 | 11.0 | the same, bfd |
| The same in one folder, not read since the start | **13.9** | 32.4 | 34.0 | 25.7 | 33.4 | 20.6 | 18.6 | 23.5 | 1.3x faster, bfd |
| Find by name on one core | **20.0** | 42.1 | 41.7 | 29.9 | 83.4 | 42.9 | 20.5 | 24.6 | the same, bfd |
| List every file of the tree | 9.95 | 36.9 | 38.1 | 17.5 | 93.1 | 29.7 | **9.75** | 10.3 | the same, bfd |
| Find large files | **22.4** | 87.9 | 86.0 | 45.7 | 95.6 |  |  |  | 2.0x faster, bfs |
| List folders two levels deep | **0.49** | 0.98 | 1.00 | 1.51 | 1.32 | 2.59 | 0.76 | 1.54 | 1.6x faster, bfd |

| find, memory in MB | brep | GNU | GNU, newest | bfs | uutils | fd | bfd | fdf |
|---|---|---|---|---|---|---|---|---|
| Find in a folder of 40 files | 0.7 | 2.7 | 3.1 | 3.3 | 3.5 | 4.1 | 4.0 | 14 |
| Find among thousands of files | 1.3 | 2.8 | 3.2 | 4.4 | 3.3 | 5.4 | 4.7 | 14 |
| Find files by name in a source tree | 6.9 | 4.3 | 4.6 | 8.4 | 3.7 | 12 | 4.8 | 16 |
| The same in one folder, not read since the start | 1.5 | 2.7 | 3.1 | 3.7 | 3.5 | 4.5 | 4.7 | 14 |
| Find by name on one core | 6.6 | 4.3 | 4.7 | 8.6 | 3.7 | 11 | 4.8 | 16 |
| List every file of the tree | 8.9 | 4.1 | 4.5 | 8.5 | 3.5 | 13 | 4.9 | 16 |
| Find large files | 5.0 | 4.2 | 4.6 | 16 | 4.0 |  |  |  |
| List folders two levels deep | 0.8 | 2.6 | 3.1 | 3.3 | 3.3 | 4.6 | 4.2 | 14 |
| the program on disk | 0.7 | 0.2 | 0.3 | 1.6 | 3.9 | 4.2 | 2.4 | 3.0 |
<!-- /second -->

## How it was measured

On December 24, 2026, on a virtual machine with 16 cores of an AMD EPYC and 32 GB, shared with others, Ubuntu 24.04. All programs took turns in each test, and their output was read through a pipe. Each test ran 5 to 200 times. A program more than 10 times slower than the fastest, and above half a second, ran only twice. "Cold" tests emptied the system's file cache before each run.

brep was commit 95ef209, built with Blood 0.0.22, like bgrep and bfd.

"Only in header files" was measured again right after the rest, for all programs and in both sets, with 40 rounds instead of 9. With 9, brep was 1.1x slower than bgrep in the second set. With 40 they tie.

Against: GNU grep 3.11 and findutils 4.9 as the system ships them, the newest GNU grep 3.12 and findutils 4.11, ripgrep 16.0.0, ugrep 7.8.5, bgrep 0.1.9 and bfd 0.1.5 from Blood, The Silver Searcher (ag) 2.2.0, krep 4.0.0, sift of June 2026, `git grep --no-index` 2.43, fastripgrep (frg) 0.3.0 without its index, fd 10.5.2, bfs 4.1.7, fdf 0.9.8 and uutils' find 0.11.0. Each was told to search everything, hidden and ignored files too, as grep and find do. Left out: tools that need an index first, such as zoekt, and hypergrep, which didn't build.

What to know when reading them:

- Tests with many threads are noisy. The same program can take twice as long a minute later, so differences below 10% may turn around in the next run. In the first set, bgrep and ripgrep took up to twice as long in large trees as a day earlier, so the distance there says less than the order.
- An empty field means that the program can't do that test in this form.
- brep pays for its speed in large trees with memory: finished output waits for its turn. With very many matches that was 130 MB, where bgrep took 18 and GNU grep 4.
- The size on disk doesn't include shared libraries. brep, ripgrep and fd need none.

[`test/opponents.sh`](../test/opponents.sh) fetches the others, and this measures it all again and draws the picture:

```sh
export OPP=~/opp/bin TREES=~/trees BIN=$PWD/dist/linux-x86_64
test/climb.py /tmp/first && SECOND=1 test/climb.py /tmp/second && docs/draw.py /tmp/first.json /tmp/second.json
```
