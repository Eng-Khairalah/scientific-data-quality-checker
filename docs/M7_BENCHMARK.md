# M7 performance measurements

17 December 2026. This appendix to [TEST_REPORT.md](TEST_REPORT.md) records T15 and NFR-03. **Pass on the documented machine after optimization.** Initially eight of ten reference measurements missed five seconds. After the change the worst reference time was 0.6816363 s in the full matrix and 3.5374173 s in a second comparison. All ten post-change runs in each series passed. Treat elapsed times as observations on a shared desktop. Even unchanged parsing and serialization varied considerably, so the entire improvement cannot be attributed to code.

## Reproduction

Windows 11 Pro 10.0.26300, Intel Core i7-13620H (10 cores, 16 logical processors), 16,473,604 KiB visible RAM. Free at the start of the two full matrices was 3,777,852 and 4,686,624 KiB respectively. Python 3.11.17, [40 exact installed versions](../requirements-win-py311.lock). Same project environment, machine and [script](../scripts/benchmark.py) throughout.

```powershell
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,TotalVisibleMemorySize,FreePhysicalMemory
.\.venv\Scripts\python.exe -B -m scripts.benchmark
```

Series A ran before the decimal shortcut. Series B ran at `c523d39`. For an additional comparison, the previous domain package and scripts were unpacked from `3e006c7` in an ignored temporary directory. With an existing `tmp/m7-qa` directory and a fresh extraction path, the same interpreter ran the following in order from each version's root, first A then B for clean, then A and B for mixed. No branch switch or change to the measurement code.

```powershell
$ErrorActionPreference='Stop'
$py=(Resolve-Path '.\.venv\Scripts\python.exe').Path
$folder='tmp/m7-qa/qa-pre-optimization'
if(Test-Path -LiteralPath $folder){throw 'Existing folder'}
git archive --format=zip -o tmp/m7-qa/qa-pre-optimization.zip 3e006c7 sdqc scripts
if ($LASTEXITCODE){throw 'Archive failed'}
Expand-Archive -LiteralPath tmp/m7-qa/qa-pre-optimization.zip -DestinationPath $folder
foreach ($quality in @('clean','mixed')) {
 foreach ($version in @($folder,'.')) {
  Push-Location $version
  try { & $py -B -m scripts.benchmark --case reference --quality $quality
   if ($LASTEXITCODE){throw 'Benchmark failed'}
  } finally { Pop-Location }
 }
}
```

- Generator v1, Python Random seed 731029 restarted for each dataset, one draw in [0,10000] per cell in row-major order. Divide by 100 and write two decimal places, UTF-8, comma, LF, header Sensor_1 through Sensor_n. In mixed data replace residues 0, 1 and 2 of the zero-based cell position modulo 997 with blank, `bad` and `9999.00` respectively. Keep every draw. The script checks actual shape, category totals, evaluation coverage, note totals and export counts.
- Approve all measurements, defaults for markers and decimal point, automatic IQR, no estimation. Fresh child per shape and quality. For each reference, one full discarded warm-up then five measured recomputations. Other shapes run once for scale only. Collect garbage before timing. No cached result. Use `perf_counter_ns` from in-memory bytes through parse, profile, config, analysis including both summaries and default recommendations. Each of the five totals must be ≤5 s for **each** reference. Upload, input generation, interaction, browser rendering, serialization and digest checks are outside. Rows/s uses median total. Times rounded to 100 ns.
- Windows K32GetProcessMemoryInfo PeakWorkingSetSize divided by 1,048,576. This is the process high-water mark across setup, warm-up, computation, export and checks. It cannot isolate a phase or predict worst-case dense issue memory. There is no maximum-size time promise.
- cProfile over the mixed reference before the change gave 5.135 s cumulative profiling and 5.330 s analysis, including 399,598 calls to `number` (3.484 s) and 199,799 to `parse_temporal` (1.861 s). Nested times overlap and include instrumentation. For signed, unpadded or padded ASCII point decimals with 1–18 digits on each side, the range is provably finite. Exact marker exclusion still takes priority. The profile can count them directly and selected columns use the same float conversion. All other cases retain the full grammar. No change to statistics, IQR, thresholds, eligibility or row order.
- The paired medians moved from 5.8974412 to 2.3456174 s clean and 4.6022092 to 2.6664211 s mixed. Across both matrices and the comparison, matching cases had identical input hashes, artifact sizes, affected counts and result digests. The combined SHA-256 covers CSV bytes, HTML with just the two timestamp values removed, statistics representations and recommendation identities, methods and rationales. Differential tests also compare the canonical results directly. No data file is needed.

## Dataset and output checks

| Case | Shape | Input bytes | Missing / invalid / flagged | Affected rows | CSV bytes | HTML bytes |
|---|---|---|---|---|---|---|
| small clean | 1000 × 10 | 59092 | 0 / 0 / 0 | 0 | 67124 | 653724 |
| small mixed | 1000 × 10 | 59038 | 11 / 11 / 11 | 13 | 69001 | 690008 |
| reference clean | 10000 × 20 | 1180255 | 0 / 0 / 0 | 0 | 1260287 | 665359 |
| reference mixed | 10000 × 20 | 1179308 | 201 / 201 / 201 | 221 | 1294875 | 1091619 |
| large clean | 50000 × 20 | 5900082 | 0 / 0 / 0 | 0 | 6300114 | 665283 |
| large mixed | 50000 × 20 | 5895330 | 1004 / 1004 / 1004 | 1104 | 6472871 | 1092616 |
| limit clean | 100000 × 20 | 11800073 | 0 / 0 / 0 | 0 | 12600105 | 665461 |
| limit mixed | 100000 × 20 | 11790596 | 2007 / 2007 / 2007 | 2207 | 12945464 | 1091501 |
| wide clean | 1000 × 100 | 590935 | 0 / 0 / 0 | 0 | 598967 | 757459 |
| wide mixed | 1000 × 100 | 590459 | 101 / 101 / 101 | 103 | 616445 | 1025369 |

| Case | Input SHA-256 | Combined result digest |
|---|---|---|
| small clean | `e2704078baa047d7b0665ea0feec8f7712ed18954c92584721fc9f6c1fe0b6f4` | `1f98353ee27be4a83ad5671ba09155eb0dcb50e6aa1e1c735796061a5f568cce` |
| small mixed | `045bd84c00ddddaeeac6382da8566900394d1ed74a5df74690c034c928d07fbc` | `07d381f2bf951fa4b153e6565fbcf31774baa5abc3a9e7ee442f5e099ce85abf` |
| reference clean | `d1c5bf550e1ffc4f44c2cab8bd27c57cba8057f3ab3673f424b9a59fed5922f0` | `408e2b0b0573e1254961916424d2115f44db70ecbe473e18fda4a1ad49759217` |
| reference mixed | `8e5276bb2d842eb3ed350cb62a02f591a30193558e0c692e311c075937829e59` | `aa88fbd4fc6afc5d6e1ad32ab1e0d8a088ef1d19bf212352bfa234a98d235759` |
| large clean | `c02d0354ebff83af86480f59624962b958d1a5d3c9997e5aada32d68df6b229c` | `f9a06a3e64fa4be415ef2e6c04042c184628d331ce55a8674a91cd3a2d5377f5` |
| large mixed | `344f5d4ec926c32cfa59c2e53baeede80f5ae9a00a46a9315a6b7929a9a3101c` | `f69fc6824b2b8a338f3c0c917d420f8e6d9b74836bed4e5da48ea1d104c62779` |
| limit clean | `6b7dc99d53915c73044080be54241563af6badd043f3b20004ec4b0f05758ee0` | `cf86756f96d8cad5ea3e6e6efc9a75da818d41077811a7cfad75e12a6b599edf` |
| limit mixed | `1ab480042c3c95df850f42ba777fcdd8d87c7b8a7fddb40d7f0ba9084b7acb97` | `24cc2c4474be81a83f4890be132719edcac7beff659edaad88ece65f9f1ed0c7` |
| wide clean | `790d3968d08236b2898ea51313db8e71e3159e3d64e4255438919a32d1440b0f` | `255492d4cffa6777df6f10de8c9250eaa99247184df764346e44a70c7ea9f18d` |
| wide mixed | `3716f1007d5bbc91ae2c23009c8c45312ec0b4e43ec3250c5829a025941cbc1a` | `e3507fba44c8a6e3eaa4486f680ae3a913667840d1072c3bb023e92a1ff496dc` |

## Analysis totals in seconds

| Series | Case | n | Min | Median | Max | Mean | Rows/s | Peak MiB | Gate |
|---|---|---|---|---|---|---|---|---|---|
| A | small clean | 1 | 0.5703412 | 0.5703412 | 0.5703412 | 0.5703412 | 1753.34 | 57.18 | — |
| A | small mixed | 1 | 0.6400724 | 0.6400724 | 0.6400724 | 0.6400724 | 1562.32 | 57.39 | — |
| A | reference clean | 5 | 5.2041591 | 6.7744563 | 8.4355620 | 6.6152172 | 1476.13 | 84.5 | Miss |
| A | reference mixed | 5 | 3.3718057 | 5.2152295 | 6.5297569 | 5.1453798 | 1917.46 | 86.52 | Miss |
| A | large clean | 1 | 19.5491979 | 19.5491979 | 19.5491979 | 19.5491979 | 2557.65 | 190.04 | — |
| A | large mixed | 1 | 36.2576136 | 36.2576136 | 36.2576136 | 36.2576136 | 1379.02 | 194.23 | — |
| A | limit clean | 1 | 60.3034772 | 60.3034772 | 60.3034772 | 60.3034772 | 1658.28 | 324.65 | — |
| A | limit mixed | 1 | 81.0777226 | 81.0777226 | 81.0777226 | 81.0777226 | 1233.38 | 331.14 | — |
| A | wide clean | 1 | 1.5589974 | 1.5589974 | 1.5589974 | 1.5589974 | 641.44 | 68.96 | — |
| A | wide mixed | 1 | 1.5948660 | 1.5948660 | 1.5948660 | 1.5948660 | 627.01 | 70.45 | — |
| B | small clean | 1 | 0.0626828 | 0.0626828 | 0.0626828 | 0.0626828 | 15953.34 | 57.21 | — |
| B | small mixed | 1 | 0.0874076 | 0.0874076 | 0.0874076 | 0.0874076 | 11440.65 | 57.11 | — |
| B | reference clean | 5 | 0.4545202 | 0.4603337 | 0.5051366 | 0.4712574 | 21723.37 | 83.59 | Pass |
| B | reference mixed | 5 | 0.6123335 | 0.6545368 | 0.6816363 | 0.6481093 | 15277.98 | 87.35 | Pass |
| B | large clean | 1 | 2.3951728 | 2.3951728 | 2.3951728 | 2.3951728 | 20875.32 | 190.04 | — |
| B | large mixed | 1 | 3.5231686 | 3.5231686 | 3.5231686 | 3.5231686 | 14191.77 | 192.3 | — |
| B | limit clean | 1 | 4.8743371 | 4.8743371 | 4.8743371 | 4.8743371 | 20515.61 | 324.6 | — |
| B | limit mixed | 1 | 6.4256678 | 6.4256678 | 6.4256678 | 6.4256678 | 15562.58 | 329.58 | — |
| B | wide clean | 1 | 0.2827905 | 0.2827905 | 0.2827905 | 0.2827905 | 3536.19 | 68.81 | — |
| B | wide mixed | 1 | 0.3519252 | 0.3519252 | 0.3519252 | 0.3519252 | 2841.51 | 70.31 | — |
| pair A | reference clean | 5 | 3.8257833 | 5.8974412 | 8.6039730 | 6.4244396 | 1695.65 | 83.68 | Miss |
| pair B | reference clean | 5 | 1.6673838 | 2.3456174 | 3.5374173 | 2.4059213 | 4263.27 | 84.03 | Pass |
| pair A | reference mixed | 5 | 1.3119862 | 4.6022092 | 7.0016301 | 4.4641807 | 2172.87 | 87.43 | Miss |
| pair B | reference mixed | 5 | 1.8811311 | 2.6664211 | 2.8782424 | 2.4129589 | 3750.35 | 87.04 | Pass |

## Individual times in seconds

| Series | Case | Run | Parse | Profile | Config | Core + statistics | Notes | Total | CSV | HTML |
|---|---|---|---|---|---|---|---|---|---|---|
| A | small clean | 1 | 0.0552215 | 0.2712337 | 0.0004160 | 0.2272591 | 0.0162109 | 0.5703412 | 0.0545431 | 1.5929914 |
| A | small mixed | 1 | 0.0497503 | 0.3576886 | 0.0009036 | 0.2267165 | 0.0050134 | 0.6400724 | 0.0320958 | 1.0941907 |
| A | reference clean | 1 | 0.3375074 | 3.2287362 | 0.0001789 | 3.0685396 | 0.1394942 | 6.7744563 | 0.7651332 | 1.2430335 |
| A | reference clean | 2 | 0.4609753 | 4.3045449 | 0.0001903 | 3.5277781 | 0.1420734 | 8.4355620 | 0.7840808 | 1.0764506 |
| A | reference clean | 3 | 0.1846447 | 3.9947420 | 0.0001949 | 2.8789571 | 0.1571968 | 7.2157355 | 0.7280561 | 0.5262738 |
| A | reference clean | 4 | 0.3578574 | 2.6337148 | 0.0001735 | 2.1609786 | 0.0514348 | 5.2041591 | 1.0924242 | 0.9753265 |
| A | reference clean | 5 | 0.2287662 | 3.2663076 | 0.0001725 | 1.8846949 | 0.0662321 | 5.4461733 | 1.0016725 | 0.8131280 |
| A | reference mixed | 1 | 0.1781947 | 1.6765056 | 0.0002255 | 1.4534001 | 0.0634798 | 3.3718057 | 0.3182159 | 0.7575720 |
| A | reference mixed | 2 | 0.3895122 | 1.8783405 | 0.0001923 | 1.7609483 | 0.0657913 | 4.0947846 | 0.7062545 | 0.8224292 |
| A | reference mixed | 3 | 0.2462710 | 3.0230578 | 0.0001905 | 3.2013892 | 0.0588484 | 6.5297569 | 0.9594512 | 1.1785959 |
| A | reference mixed | 4 | 0.5269962 | 2.9808130 | 0.0005054 | 1.6369867 | 0.0699282 | 5.2152295 | 0.6714559 | 1.0534165 |
| A | reference mixed | 5 | 0.2345273 | 2.5577448 | 0.0001709 | 3.6334001 | 0.0894790 | 6.5153221 | 1.0097315 | 1.0622669 |
| A | large clean | 1 | 0.9342894 | 11.7876645 | 0.0028240 | 6.5250627 | 0.2993573 | 19.5491979 | 1.5922889 | 1.6787187 |
| A | large mixed | 1 | 2.2249727 | 16.7164835 | 0.0020934 | 16.8989213 | 0.4151427 | 36.2576136 | 3.4910028 | 2.2062222 |
| A | limit clean | 1 | 5.6992361 | 36.7859134 | 0.0008400 | 16.9423332 | 0.8751545 | 60.3034772 | 6.5175509 | 1.8816595 |
| A | limit mixed | 1 | 4.5955371 | 38.4652039 | 0.0005782 | 36.8066801 | 1.2097233 | 81.0777226 | 8.2692242 | 1.2179537 |
| A | wide clean | 1 | 0.1105747 | 0.8772042 | 0.0014052 | 0.5384937 | 0.0313196 | 1.5589974 | 0.1428888 | 0.6232948 |
| A | wide mixed | 1 | 0.0910629 | 0.7727218 | 0.0017276 | 0.6978418 | 0.0315119 | 1.5948660 | 0.1249400 | 0.6320668 |
| B | small clean | 1 | 0.0115279 | 0.0093127 | 0.0001636 | 0.0378715 | 0.0038071 | 0.0626828 | 0.0222360 | 0.5987016 |
| B | small mixed | 1 | 0.0141206 | 0.0126700 | 0.0001746 | 0.0549786 | 0.0054638 | 0.0874076 | 0.0394776 | 1.3186362 |
| B | reference clean | 1 | 0.1198232 | 0.0717413 | 0.0001155 | 0.2765732 | 0.0368834 | 0.5051366 | 0.2258833 | 0.1760954 |
| B | reference clean | 2 | 0.0819530 | 0.0748760 | 0.0001018 | 0.2793040 | 0.0240989 | 0.4603337 | 0.1300650 | 0.1611653 |
| B | reference clean | 3 | 0.0868299 | 0.0739230 | 0.0000967 | 0.2637389 | 0.0308359 | 0.4554244 | 0.1369694 | 0.1557152 |
| B | reference clean | 4 | 0.0933966 | 0.0800843 | 0.0001020 | 0.2836914 | 0.0235979 | 0.4808722 | 0.1314405 | 0.1570917 |
| B | reference clean | 5 | 0.0872700 | 0.0794548 | 0.0000963 | 0.2638592 | 0.0238399 | 0.4545202 | 0.1304230 | 0.1550376 |
| B | reference mixed | 1 | 0.0859237 | 0.0761954 | 0.0000941 | 0.4268281 | 0.0278103 | 0.6168516 | 0.1341455 | 0.1919062 |
| B | reference mixed | 2 | 0.0946601 | 0.0877329 | 0.0001279 | 0.4645188 | 0.0281485 | 0.6751882 | 0.1339383 | 0.1698279 |
| B | reference mixed | 3 | 0.0874354 | 0.0880186 | 0.0000954 | 0.4071051 | 0.0296790 | 0.6123335 | 0.1365715 | 0.1779954 |
| B | reference mixed | 4 | 0.0872360 | 0.0832656 | 0.0001161 | 0.4530021 | 0.0309170 | 0.6545368 | 0.1428186 | 0.1890261 |
| B | reference mixed | 5 | 0.1200192 | 0.0842001 | 0.0000914 | 0.4502811 | 0.0270445 | 0.6816363 | 0.1369270 | 0.1756451 |
| B | large clean | 1 | 0.4750218 | 0.3941728 | 0.0012839 | 1.3722483 | 0.1524460 | 2.3951728 | 0.7162960 | 0.3731263 |
| B | large mixed | 1 | 0.5831291 | 0.5683207 | 0.0022846 | 2.2217528 | 0.1476814 | 3.5231686 | 0.8105078 | 0.2842042 |
| B | limit clean | 1 | 0.9770125 | 0.7917866 | 0.0001351 | 2.8580785 | 0.2473244 | 4.8743371 | 1.4130165 | 0.3028888 |
| B | limit mixed | 1 | 1.0024565 | 0.8952613 | 0.0001293 | 4.2522667 | 0.2755540 | 6.4256678 | 1.3768715 | 0.2670459 |
| B | wide clean | 1 | 0.0466755 | 0.0393467 | 0.0007112 | 0.1766758 | 0.0193813 | 0.2827905 | 0.0604934 | 0.2779413 |
| B | wide mixed | 1 | 0.0538105 | 0.0414551 | 0.0007216 | 0.2406860 | 0.0152520 | 0.3519252 | 0.0657055 | 0.2455158 |
| pair A | reference clean | 1 | 0.3068799 | 2.5548792 | 0.0004551 | 2.3337638 | 0.2362317 | 5.4322097 | 0.6730083 | 0.9613689 |
| pair A | reference clean | 2 | 0.4654768 | 4.4047010 | 0.0006523 | 3.6038042 | 0.1293387 | 8.6039730 | 0.6934640 | 1.3371758 |
| pair A | reference clean | 3 | 0.5144338 | 5.1690474 | 0.0005433 | 2.6295348 | 0.0492313 | 8.3627906 | 0.9999578 | 0.7246357 |
| pair A | reference clean | 4 | 0.4064788 | 2.1701436 | 0.0001743 | 3.2644374 | 0.0562071 | 5.8974412 | 0.5324573 | 1.0053834 |
| pair A | reference clean | 5 | 0.4165388 | 2.1730768 | 0.0002200 | 1.1597370 | 0.0762107 | 3.8257833 | 0.3498075 | 0.3882843 |
| pair B | reference clean | 1 | 0.5745217 | 0.3550937 | 0.0005960 | 0.7317973 | 0.0615000 | 1.7235087 | 0.3132111 | 0.4961942 |
| pair B | reference clean | 2 | 0.1948384 | 0.1902583 | 0.0002125 | 1.0374937 | 0.2445809 | 1.6673838 | 0.9352851 | 0.8978654 |
| pair B | reference clean | 3 | 0.2674328 | 0.6386683 | 0.0008370 | 1.2223967 | 0.2162826 | 2.3456174 | 0.5879427 | 0.9257126 |
| pair B | reference clean | 4 | 0.3926823 | 0.6532097 | 0.0006967 | 1.6535248 | 0.0555656 | 2.7556791 | 0.6842033 | 0.8815438 |
| pair B | reference clean | 5 | 0.6041672 | 0.4477741 | 0.0007137 | 2.2516662 | 0.2330961 | 3.5374173 | 1.1004659 | 0.7382550 |
| pair A | reference mixed | 1 | 0.0874405 | 0.5892797 | 0.0000964 | 0.5934939 | 0.0416757 | 1.3119862 | 0.1553812 | 0.5775274 |
| pair A | reference mixed | 2 | 0.1846854 | 3.4500254 | 0.0001514 | 1.9385891 | 0.0637335 | 5.6371848 | 0.3240195 | 0.5077134 |
| pair A | reference mixed | 3 | 0.1970286 | 3.4285096 | 0.0004139 | 3.1091170 | 0.2665610 | 7.0016301 | 0.6195273 | 0.4409092 |
| pair A | reference mixed | 4 | 0.2106837 | 1.8201008 | 0.0001801 | 1.6664468 | 0.0704817 | 3.7678931 | 0.3078829 | 0.4692164 |
| pair A | reference mixed | 5 | 0.1620823 | 2.2477955 | 0.0002329 | 2.1252858 | 0.0668127 | 4.6022092 | 0.3090609 | 0.4314102 |
| pair B | reference mixed | 1 | 0.1895447 | 0.1794103 | 0.0002088 | 1.3749146 | 0.1370527 | 1.8811311 | 0.8314416 | 0.9829239 |
| pair B | reference mixed | 2 | 0.4981242 | 0.2505752 | 0.0001833 | 2.0472374 | 0.0821223 | 2.8782424 | 0.4357655 | 0.8183097 |
| pair B | reference mixed | 3 | 0.2068730 | 0.3828628 | 0.0006526 | 2.0093565 | 0.1428811 | 2.7426260 | 0.4808303 | 1.6842749 |
| pair B | reference mixed | 4 | 0.1993162 | 0.2349370 | 0.0003411 | 1.3915986 | 0.0701808 | 1.8963737 | 0.3332421 | 0.5721636 |
| pair B | reference mixed | 5 | 0.5381443 | 0.3904902 | 0.0002137 | 1.6340200 | 0.1035529 | 2.6664211 | 0.6574864 | 1.0229401 |
