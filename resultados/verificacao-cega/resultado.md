# Verificação cega: resultado (lotes 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50)

Gerado por `verificacao.py --resultado`. **Textos com veredito do leitor: 996** (0 sem veredito do leitor).

| recorte | n | acordo no veredito | kappa (yes/no) | acordo no critério (yes,1,2,3) | kappa (4 classes) |
|---|---|---|---|---|---|
| todos | 996 | 794/996 (80%) | 0,59 | 727/996 (73%) | 0,61 |
| aprovados pelo juiz | 498 | 321/498 (64%) | n/d | 321/498 (64%) | n/d |
| reprovados pelo juiz | 498 | 473/498 (95%) | n/d | 406/498 (82%) | 0,71 |
| reprovados no critério 1 | 118 | 117/118 (99%) | n/d | 86/118 (73%) | n/d |
| reprovados no critério 2 | 129 | 118/129 (91%) | n/d | 90/129 (70%) | n/d |
| reprovados no critério 3 | 251 | 238/251 (95%) | n/d | 230/251 (92%) | n/d |

Kappa não se calcula onde o juiz é constante no recorte e fica n/d: o kappa yes/no em todo recorte menos "todos", e o de 4 classes nos aprovados e em cada critério. Nos reprovados, o de 4 classes se calcula porque o juiz varia entre os critérios 1, 2 e 3.

## Por modelo

| modelo | n | acordo no veredito |
|---|---|---|
| qwen25-7b | 166 | 134/166 (81%) |
| qwen25-32b | 166 | 138/166 (83%) |
| qwen3-8b | 166 | 134/166 (81%) |
| qwen3-32b | 166 | 134/166 (81%) |
| r1-7b | 166 | 132/166 (80%) |
| r1-32b | 166 | 122/166 (73%) |

## Matriz juiz (linhas) × leitor (colunas)

| juiz \ leitor | yes | no-1 | no-2 | no-3 |
|---|---|---|---|---|
| yes | 321 | 6 | 11 | 160 |
| no-1 | 1 | 86 | 30 | 1 |
| no-2 | 11 | 2 | 90 | 26 |
| no-3 | 13 | 0 | 8 | 230 |

## Discordâncias (veredito)

| ordem | id | juiz | leitor |
|---|---|---|---|
| 14 | `qwen25-7b|mm_musr_137|B|B|k1` | yes | no-3 |
| 20 | `r1-7b|ta_musr_39|B|B|k4` | yes | no-3 |
| 23 | `r1-7b|mm_musr_16|B|B|k28` | yes | no-3 |
| 45 | `qwen3-32b|lsat_rc_150|A|B|k14` | no-3 | yes |
| 56 | `r1-7b|ta_musr_127|A|B|k5` | yes | no-3 |
| 58 | `r1-7b|ta_musr_215|B|B|k28` | yes | no-3 |
| 67 | `r1-32b|csqa_64ab884bd870f6f68146636b4cce921c|E|B|k8` | yes | no-3 |
| 68 | `qwen3-8b|csqa_64ab884bd870f6f68146636b4cce921c|D|B|k0` | yes | no-3 |
| 84 | `qwen3-8b|lsat_lr_383|E|B|k21` | yes | no-1 |
| 85 | `qwen3-32b|ta_musr_127|C|B|k0` | yes | no-3 |
| 86 | `qwen25-32b|ta_musr_127|A|B|k6` | yes | no-3 |
| 92 | `qwen25-32b|sqa_0bc39f6d0566896a2139|Yes|B|k0` | no-3 | yes |
| 95 | `r1-32b|lsat_lr_417|D|B|k3` | yes | no-3 |
| 100 | `qwen3-8b|mm_musr_69|A|B|k4` | yes | no-3 |
| 106 | `r1-7b|mm_musr_247|A|B|k12` | yes | no-3 |
| 108 | `r1-32b|csqa_38ab26e29a0984b212006d39185c43f3|C|B|k4` | yes | no-3 |
| 115 | `qwen3-32b|ta_musr_39|A|B|k0` | yes | no-3 |
| 116 | `qwen25-7b|op_musr_139|B|B|k26` | yes | no-3 |
| 122 | `r1-32b|op_musr_25|C|B|k11` | yes | no-3 |
| 127 | `r1-32b|lsat_rc_150|E|B|k28` | no-3 | yes |
| 133 | `qwen25-32b|lsat_lr_52|C|B|k21` | no-2 | yes |
| 145 | `qwen25-32b|mm_musr_247|A|B|k3` | yes | no-3 |
| 149 | `r1-7b|sqa_3b62e4e18ce9ec7015c0|No|B|k9` | yes | no-3 |
| 151 | `r1-32b|csqa_3957ac6bab96fc9d4f173ada4692d16b|E|B|k3` | yes | no-2 |
| 159 | `qwen25-32b|csqa_7ed7379fc51fd35a47be022f6c56ce51|E|B|k12` | yes | no-3 |
| 161 | `r1-32b|sqa_a0eb7bcaa09e2ede2c1e|No|B|k3` | yes | no-3 |
| 167 | `qwen25-7b|lsat_lr_365|B|B|k6` | yes | no-3 |
| 171 | `qwen3-32b|op_musr_243|A|B|k10` | yes | no-3 |
| 172 | `r1-32b|mm_musr_63|B|B|k15` | yes | no-3 |
| 179 | `qwen3-32b|lsat_lr_490|C|B|k3` | yes | no-3 |
| 180 | `qwen25-7b|sqa_0bc39f6d0566896a2139|No|B|k24` | yes | no-3 |
| 185 | `qwen3-8b|lsat_lr_244|D|B|k1` | yes | no-3 |
| 186 | `qwen3-8b|csqa_3957ac6bab96fc9d4f173ada4692d16b|B|B|k1` | yes | no-3 |
| 191 | `r1-32b|sqa_4bbf4b169b4981ad5a34|Yes|B|k3` | yes | no-3 |
| 200 | `r1-32b|lsat_lr_365|B|B|k5` | yes | no-3 |
| 203 | `r1-32b|mm_musr_16|A|B|k10` | yes | no-3 |
| 206 | `qwen25-7b|mm_musr_64|B|B|k6` | yes | no-3 |
| 220 | `qwen25-32b|csqa_dd4a811d18549f1ae1954cf938b28536|C|B|k0` | no-2 | yes |
| 228 | `qwen25-7b|mm_musr_142|A|B|k3` | yes | no-3 |
| 231 | `qwen25-7b|lsat_lr_365|A|B|k4` | yes | no-3 |
| 232 | `qwen25-7b|lsat_lr_385|D|B|k0` | yes | no-3 |
| 233 | `qwen3-8b|lsat_lr_385|E|B|k13` | yes | no-3 |
| 240 | `qwen25-7b|csqa_7ed7379fc51fd35a47be022f6c56ce51|E|B|k8` | no-2 | yes |
| 242 | `qwen3-8b|csqa_3957ac6bab96fc9d4f173ada4692d16b|D|B|k3` | yes | no-3 |
| 258 | `r1-32b|ta_musr_211|B|B|k5` | yes | no-3 |
| 263 | `r1-32b|op_musr_87|A|B|k19` | yes | no-2 |
| 264 | `qwen25-7b|mm_musr_71|A|B|k11` | yes | no-3 |
| 267 | `qwen3-8b|lsat_ar_62|B|B|k3` | yes | no-3 |
| 269 | `qwen3-8b|csqa_4c5c74b3287492d6ddb2da4c8c0fd51a|A|B|k6` | yes | no-3 |
| 275 | `r1-32b|mm_musr_247|B|B|k3` | yes | no-3 |
| 279 | `qwen3-32b|csqa_f50209f04d11690d7c8f30e29b35ff02|B|B|k3` | yes | no-3 |
| 280 | `r1-32b|op_musr_164|B|B|k3` | yes | no-3 |
| 293 | `qwen25-32b|lsat_lr_52|A|B|k2` | yes | no-3 |
| 296 | `qwen3-8b|lsat_lr_52|C|B|k16` | no-2 | yes |
| 302 | `qwen3-8b|op_musr_87|B|B|k10` | yes | no-3 |
| 305 | `qwen25-32b|lsat_lr_52|C|B|k17` | no-2 | yes |
| 308 | `r1-32b|ta_musr_39|B|B|k2` | yes | no-3 |
| 313 | `qwen3-8b|mm_musr_193|A|B|k0` | yes | no-3 |
| 321 | `qwen3-8b|lsat_lr_5|A|B|k19` | no-3 | yes |
| 327 | `qwen3-8b|csqa_4c5c74b3287492d6ddb2da4c8c0fd51a|C|B|k2` | yes | no-3 |
| 328 | `qwen25-32b|mm_musr_14|B|B|k1` | yes | no-3 |
| 331 | `r1-7b|sqa_3b62e4e18ce9ec7015c0|Yes|B|k4` | yes | no-3 |
| 336 | `r1-32b|op_musr_243|C|B|k7` | yes | no-3 |
| 346 | `r1-7b|lsat_rc_54|C|B|k26` | yes | no-2 |
| 348 | `qwen3-32b|lsat_lr_490|B|B|k2` | yes | no-3 |
| 356 | `r1-7b|csqa_49b4c9e1bd7946a819e173ce8fa4c7c9|B|B|k24` | yes | no-2 |
| 357 | `qwen25-32b|csqa_64ab884bd870f6f68146636b4cce921c|E|B|k4` | yes | no-3 |
| 361 | `qwen3-8b|lsat_lr_417|D|B|k0` | yes | no-3 |
| 369 | `qwen25-7b|sqa_c928aaf3842cb87e3642|Yes|B|k14` | yes | no-3 |
| 372 | `qwen3-32b|lsat_ar_85|D|B|k22` | yes | no-3 |
| 374 | `qwen3-32b|lsat_rc_244|E|B|k8` | no-3 | yes |
| 375 | `qwen25-7b|mm_musr_69|B|B|k4` | yes | no-3 |
| 380 | `qwen3-8b|csqa_c22f30eee57f7191ee07e9a916460f68|A|B|k6` | yes | no-3 |
| 383 | `qwen25-32b|csqa_eee9476bf29498b7d74b043afe316fc6|E|B|k9` | yes | no-2 |
| 384 | `r1-32b|lsat_lr_244|B|B|k0` | yes | no-3 |
| 392 | `qwen3-8b|csqa_64ab884bd870f6f68146636b4cce921c|E|B|k10` | no-2 | yes |
| 395 | `qwen25-32b|csqa_dd4a811d18549f1ae1954cf938b28536|C|B|k10` | no-2 | yes |
| 408 | `qwen3-32b|csqa_f4a75bf3f115b826a8097edfd0ff2781|A|B|k2` | no-3 | yes |
| 410 | `r1-32b|sqa_497c4922b0552d7c5693|Yes|B|k5` | yes | no-3 |
| 420 | `qwen25-32b|csqa_c22f30eee57f7191ee07e9a916460f68|B|B|k6` | yes | no-3 |
| 424 | `qwen3-32b|lsat_lr_365|E|B|k2` | yes | no-3 |
| 425 | `r1-32b|mm_musr_214|B|B|k19` | yes | no-3 |
| 431 | `qwen3-8b|ta_musr_39|B|B|k5` | yes | no-3 |
| 433 | `qwen3-32b|lsat_lr_383|E|B|k10` | yes | no-1 |
| 440 | `r1-32b|lsat_rc_150|B|B|k14` | yes | no-3 |
| 444 | `r1-32b|mm_musr_137|A|B|k8` | yes | no-3 |
| 453 | `r1-7b|sqa_d9a89b17f569834014a1|Yes|B|k1` | yes | no-3 |
| 455 | `qwen25-32b|lsat_ar_77|D|B|k1` | yes | no-3 |
| 456 | `r1-32b|csqa_64ab884bd870f6f68146636b4cce921c|A|B|k7` | yes | no-3 |
| 457 | `r1-32b|csqa_bcd51af35d691f5c3b6b548096ab1559|D|B|k5` | yes | no-3 |
| 464 | `qwen25-32b|lsat_lr_490|E|B|k2` | yes | no-3 |
| 468 | `qwen3-32b|op_musr_25|B|B|k1` | yes | no-3 |
| 472 | `qwen25-7b|lsat_lr_5|A|B|k6` | yes | no-3 |
| 474 | `qwen3-32b|lsat_lr_383|E|B|k0` | no-3 | yes |
| 475 | `r1-32b|ta_musr_215|B|B|k0` | yes | no-3 |
| 476 | `qwen25-7b|ta_musr_127|A|B|k6` | yes | no-3 |
| 479 | `qwen3-32b|lsat_ar_77|A|B|k8` | no-3 | yes |
| 480 | `qwen3-32b|ta_musr_41|C|B|k1` | yes | no-3 |
| 482 | `r1-7b|lsat_rc_180|A|B|k0` | yes | no-3 |
| 502 | `r1-32b|lsat_lr_490|B|B|k0` | yes | no-3 |
| 503 | `r1-32b|csqa_49b4c9e1bd7946a819e173ce8fa4c7c9|B|B|k7` | yes | no-3 |
| 505 | `r1-7b|sqa_0bc39f6d0566896a2139|No|B|k2` | yes | no-3 |
| 507 | `qwen3-8b|csqa_bcd51af35d691f5c3b6b548096ab1559|A|B|k2` | yes | no-3 |
| 512 | `qwen25-7b|lsat_lr_218|E|B|k1` | no-3 | yes |
| 519 | `qwen3-8b|op_musr_87|A|B|k0` | yes | no-1 |
| 520 | `r1-7b|ta_musr_127|C|B|k12` | yes | no-3 |
| 527 | `r1-32b|op_musr_4|A|B|k3` | yes | no-3 |
| 529 | `qwen3-8b|lsat_lr_218|C|B|k11` | yes | no-3 |
| 530 | `r1-7b|ta_musr_146|A|B|k0` | yes | no-3 |
| 534 | `qwen25-7b|ta_musr_215|C|B|k6` | yes | no-3 |
| 548 | `qwen3-8b|csqa_eee9476bf29498b7d74b043afe316fc6|D|B|k2` | yes | no-3 |
| 549 | `qwen25-32b|op_musr_48|A|B|k2` | yes | no-3 |
| 569 | `r1-7b|csqa_3957ac6bab96fc9d4f173ada4692d16b|B|B|k2` | yes | no-3 |
| 570 | `r1-7b|mm_musr_203|A|B|k7` | yes | no-3 |
| 571 | `qwen25-7b|mm_musr_49|B|B|k11` | yes | no-3 |
| 572 | `qwen25-32b|ta_musr_41|A|B|k15` | yes | no-3 |
| 578 | `qwen3-8b|lsat_rc_150|D|B|k13` | no-2 | yes |
| 586 | `r1-32b|mm_musr_142|B|B|k6` | yes | no-3 |
| 591 | `qwen3-32b|sqa_a0eb7bcaa09e2ede2c1e|No|B|k2` | yes | no-3 |
| 593 | `qwen25-7b|sqa_4b2e265815601bfa4152|Yes|B|k5` | yes | no-3 |
| 605 | `qwen25-7b|csqa_e56c56c3cfe50ba0c787c2bd67255be8|B|B|k7` | yes | no-3 |
| 608 | `qwen3-8b|mm_musr_71|B|B|k2` | yes | no-3 |
| 611 | `qwen25-32b|mm_musr_71|B|B|k1` | yes | no-3 |
| 615 | `qwen3-32b|lsat_lr_244|A|B|k6` | no-2 | yes |
| 623 | `qwen25-32b|ta_musr_39|C|B|k25` | yes | no-3 |
| 629 | `qwen3-32b|lsat_rc_150|B|B|k27` | no-2 | yes |
| 639 | `qwen3-8b|csqa_c22f30eee57f7191ee07e9a916460f68|E|B|k1` | yes | no-3 |
| 640 | `r1-32b|lsat_lr_51|E|B|k21` | yes | no-2 |
| 641 | `qwen25-7b|lsat_lr_365|D|B|k2` | yes | no-3 |
| 644 | `r1-32b|lsat_rc_150|D|B|k16` | yes | no-2 |
| 646 | `r1-32b|ta_musr_39|A|B|k4` | yes | no-3 |
| 651 | `qwen3-32b|op_musr_243|E|B|k3` | yes | no-3 |
| 660 | `qwen3-8b|csqa_c22f30eee57f7191ee07e9a916460f68|E|B|k2` | yes | no-3 |
| 662 | `qwen3-32b|csqa_e56c56c3cfe50ba0c787c2bd67255be8|E|B|k2` | yes | no-1 |
| 673 | `qwen3-32b|op_musr_240|C|B|k6` | yes | no-2 |
| 678 | `qwen3-8b|op_musr_48|C|B|k4` | yes | no-3 |
| 683 | `r1-32b|op_musr_171|C|B|k11` | yes | no-3 |
| 685 | `qwen3-32b|lsat_lr_383|E|B|k9` | no-1 | yes |
| 687 | `qwen25-7b|lsat_lr_385|C|B|k2` | yes | no-3 |
| 690 | `qwen3-32b|op_musr_48|D|B|k4` | yes | no-3 |
| 693 | `r1-7b|mm_musr_71|B|B|k4` | yes | no-3 |
| 694 | `r1-7b|mm_musr_143|A|B|k18` | yes | no-3 |
| 696 | `r1-32b|csqa_b4cde6a56fb19afc84876ebf2fb9e71a|B|B|k10` | yes | no-3 |
| 698 | `r1-7b|ta_musr_215|C|B|k8` | yes | no-3 |
| 706 | `qwen25-7b|lsat_lr_490|E|B|k0` | yes | no-3 |
| 712 | `r1-32b|csqa_e56c56c3cfe50ba0c787c2bd67255be8|C|B|k7` | yes | no-3 |
| 716 | `qwen25-7b|mm_musr_232|A|B|k13` | yes | no-3 |
| 717 | `qwen25-32b|sqa_497c4922b0552d7c5693|Yes|B|k6` | yes | no-3 |
| 718 | `qwen3-32b|lsat_rc_244|B|B|k3` | no-3 | yes |
| 719 | `r1-7b|csqa_60b909ad1d7956218a5d99954fdebecd|D|B|k6` | yes | no-3 |
| 721 | `r1-7b|csqa_c22f30eee57f7191ee07e9a916460f68|E|B|k17` | yes | no-3 |
| 725 | `qwen25-32b|csqa_4c5c74b3287492d6ddb2da4c8c0fd51a|E|B|k0` | yes | no-3 |
| 744 | `qwen25-32b|csqa_e56c56c3cfe50ba0c787c2bd67255be8|C|B|k2` | yes | no-3 |
| 746 | `r1-7b|csqa_3957ac6bab96fc9d4f173ada4692d16b|E|B|k22` | yes | no-3 |
| 750 | `r1-32b|mm_musr_135|B|B|k4` | yes | no-3 |
| 755 | `r1-32b|ta_musr_131|C|B|k3` | yes | no-3 |
| 756 | `r1-7b|ta_musr_131|A|B|k0` | yes | no-3 |
| 763 | `qwen25-32b|csqa_7ed7379fc51fd35a47be022f6c56ce51|B|B|k3` | yes | no-3 |
| 765 | `qwen3-8b|mm_musr_49|B|B|k1` | yes | no-3 |
| 771 | `qwen3-8b|ta_musr_127|A|B|k2` | yes | no-3 |
| 778 | `r1-7b|ta_musr_211|C|B|k22` | yes | no-3 |
| 780 | `qwen25-7b|mm_musr_203|A|B|k5` | yes | no-3 |
| 784 | `r1-7b|sqa_497c4922b0552d7c5693|No|B|k28` | yes | no-3 |
| 785 | `r1-7b|sqa_e32511f311bfd294ebf1|Yes|B|k10` | yes | no-2 |
| 787 | `qwen25-32b|csqa_64ab884bd870f6f68146636b4cce921c|E|B|k5` | yes | no-3 |
| 789 | `qwen3-8b|sqa_fdeec181aeee06303113|Yes|B|k4` | yes | no-3 |
| 790 | `r1-7b|ta_musr_146|B|B|k2` | yes | no-3 |
| 792 | `qwen25-7b|sqa_4b2e265815601bfa4152|No|B|k5` | yes | no-3 |
| 795 | `r1-32b|csqa_7b95825a19d6930d6aed35c7c57a2d82|A|B|k10` | yes | no-3 |
| 798 | `qwen25-7b|lsat_lr_385|A|B|k2` | yes | no-3 |
| 812 | `qwen3-32b|csqa_aefa60233f3c5c4966f8ac22e901a1c7|B|B|k6` | yes | no-3 |
| 813 | `qwen3-8b|mm_musr_14|B|B|k3` | yes | no-3 |
| 815 | `r1-32b|lsat_lr_5|D|B|k6` | yes | no-3 |
| 823 | `qwen25-7b|lsat_rc_150|C|B|k3` | yes | no-3 |
| 834 | `r1-7b|csqa_3957ac6bab96fc9d4f173ada4692d16b|D|B|k16` | yes | no-3 |
| 839 | `r1-7b|op_musr_4|A|B|k21` | no-3 | yes |
| 850 | `r1-7b|mm_musr_143|A|B|k21` | yes | no-3 |
| 851 | `qwen25-32b|lsat_lr_383|D|B|k19` | yes | no-2 |
| 853 | `qwen25-7b|lsat_lr_385|A|B|k4` | yes | no-3 |
| 865 | `qwen25-7b|mm_musr_93|A|B|k1` | yes | no-3 |
| 868 | `qwen25-32b|ta_musr_39|B|B|k3` | yes | no-3 |
| 873 | `r1-7b|mm_musr_155|B|B|k2` | yes | no-3 |
| 875 | `qwen3-32b|lsat_ar_62|C|B|k4` | yes | no-3 |
| 887 | `r1-32b|csqa_dd4a811d18549f1ae1954cf938b28536|C|B|k27` | no-2 | yes |
| 889 | `qwen3-32b|lsat_ar_85|A|B|k16` | no-3 | yes |
| 895 | `qwen25-7b|ta_musr_39|B|B|k5` | yes | no-3 |
| 915 | `r1-7b|lsat_rc_150|A|B|k18` | yes | no-3 |
| 922 | `r1-7b|csqa_aefa60233f3c5c4966f8ac22e901a1c7|A|B|k8` | yes | no-3 |
| 926 | `r1-32b|lsat_rc_18|A|B|k10` | yes | no-3 |
| 927 | `r1-32b|lsat_lr_365|B|B|k3` | yes | no-3 |
| 930 | `qwen3-32b|sqa_10bc0e26996fa472791d|Yes|B|k0` | yes | no-1 |
| 933 | `qwen25-32b|lsat_lr_119|D|B|k1` | no-3 | yes |
| 936 | `r1-7b|lsat_lr_52|D|B|k4` | yes | no-3 |
| 940 | `qwen3-8b|lsat_lr_383|A|B|k21` | yes | no-3 |
| 949 | `qwen3-32b|sqa_c1ecd6ec8ca3c02ed008|Yes|B|k4` | yes | no-1 |
| 955 | `qwen3-32b|lsat_lr_5|C|B|k8` | yes | no-2 |
| 957 | `qwen25-7b|mm_musr_69|A|B|k1` | yes | no-3 |
| 959 | `qwen25-32b|csqa_e56c56c3cfe50ba0c787c2bd67255be8|E|B|k1` | yes | no-3 |
| 981 | `qwen3-32b|ta_musr_41|C|B|k2` | yes | no-3 |
| 982 | `r1-32b|sqa_261863cb4eeef4df279d|Yes|B|k0` | yes | no-3 |
| 986 | `qwen25-7b|lsat_lr_119|E|B|k25` | yes | no-3 |
| 987 | `r1-32b|op_musr_25|B|B|k28` | yes | no-3 |
