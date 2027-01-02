# Mahoraga 227 · Private research note · Rohit Kumar Gond · 2 January 2027

Run python quant227.py in an extracted working copy with Python 3.12, NumPy and Pillow. Compare stdout to log.txt. The script rewrites scores-*.csv. Preserve the original copy for comparison. Study 226 dependencies are included. Only quant227.py is the experiment entry point.

## Does precision change assisted recall?
Same three frozen checkpoints, two feed-forward widths, four frame bindings in 24 permutations each, 288 repeated trials per width. Python sorts public timestamps and maps identities before the model recalls bindings. These are repeated observations of four facts, with no blind forensic or long-context test. Direct timestamp generation failed in every configuration. The auxiliary projection stays fixed. No retraining.

|Precision|Packed weight bytes|64 correct|128 correct|
|---|---:|---:|---:|
|FP32|200064|269|269|
|8|52772|269|269|
|4|27764|268|266|
|Feed-forward 4, rest 8|40484|266|269|
|Attention 4, rest 8|43556|269|267|
|4 grouped by 16 where divisible, otherwise row|37116|260|266|

Symmetric maximum absolute scaling per row except grouped variant. Counts include FP32 scales and the full shared model at either width. Excludes auxiliary projection, file headers, runtime buffers, interpreter and code. Four-bit values are packed and checked on unpacking. Inference uses restored FP32 weights. No speed, energy or RAM reduction established. Equal counts allow different predictions. Grouped precision hurt checkpoint 18102 particularly. Keep 8-bit as the reference for the next trial. Test whether it stays within one percentage point at each width on fresh independent records with numbers and unfamiliar phrasing.

## Design review
This is an independent rounding baseline. No third-party inference engine was installed or benchmarked.
- https://github.com/ashhart/HKV moves long attention history between storage and memory. The 48-position bridge recomputes attention. A future incremental decoder would have only 36 KiB of raw FP32 KV for one full sequence at 2 layers, 48 dimensions and 48 positions. Test resident caching before disk paging.
- https://lookatmyquant.com/qwen4/ compares resident and disk-streamed experts. Our dense model lacks routed experts. Measure memory, disk and latency separately.
- https://github.com/sybil-solutions/skill-distill replays a successful procedure with a student. Test disjoint inputs, negations, refusal and rollback before retaining any procedure.
- Public metadata source https://github.com/hackthebox/cyber-apocalypse-ctf-2026/blob/main/forensics/Deception%20Strategy/README.md
