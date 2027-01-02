# Mahoraga · coding agent handoff

Project lead — Rohit Kumar Gond. Snapshot through study 228. Historical material marked private describes the original research setting. This copy is released by the project owner.

## Reproduce first

1. Run `cd Mahoraga-Chat && python3 test_lab.py` from the repository root. Expect 6/18 before and 15/18 after twelve manual labels. The HTTP tests simulate Qwen and search. They do not demonstrate autonomous skill acquisition.
2. In a separate checkout or working copy with Python 3.12, NumPy and Pillow, run `cd m227 && python3 quant227.py`. Compare stdout with log.txt. The script rewrites six score tables. INT8 preserves 538/576 assisted answers on repeated bindings of four facts. FP32 computation follows unpacking. Storage savings do not establish RAM or latency improvements.
3. From the root run `PYTHONPATH=m227 python3 builddemo.py` to regenerate the offline demo. The builder also writes /tmp/check.js on Unix. Run it with Node to compare 96 outputs against Python.
4. Read Mahoraga-Chat/README.md before using any live service. Search requires confirmation. Never send private source files or chat history in search terms.

## Work next

Test a real local Qwen teacher and approved corrections against manual labels and fixed keywords on unseen mixed requests at the same label budget. Measure routing errors, abstentions, memory growth and undo fidelity. Separate teacher availability from the student test. Check on an actual Mac before claiming device readiness.

Long term, train an independent elastic language model. Preserve compact and expanded performance at matched compute. Keep native results separate from external models, tools and scripted helpers. Keep failing trials. Code suggestions are review-only, with no autonomous execution. No live Hack The Box validation was performed.
