# Mahoraga Chat · Private prototype 228
Rohit Kumar Gond · 2 January 2027

## Run on a Mac
Install Python 3.9 or later from https://www.python.org/downloads/macos/ and Ollama from https://ollama.com/download/mac if needed. Open Ollama. In Terminal run
```
ollama pull qwen3:4b
```
The model download uses the internet. It is separate from this archive. Use a local model only. After extracting the zip, open Terminal in the Mahoraga-Chat folder and run
```
python3 app.py
```
Use the local address printed if your browser does not open. Stop with Control+C. Restart after downloading the model to refresh the startup indicator. No pip dependencies. No phone app.

## Try it
1. Enter “look into HorizonKV” and click Ask Qwen. Check the label and select research if needed. Approve lesson. The teacher cannot approve itself.
2. Replace the text with “look into SSD prefetch”. Auto should route to research after that first lesson, even with Ollama closed. The untrained student defaults to chat. A manual mode always overrides it.
3. With Ollama running, put only public keywords or owner/repo in the search field, such as ashhart/HKV. Confirm to send those terms to GitHub and arXiv. The query also reaches those services when it is a repo name. Up to two README excerpts or descriptions and two abstracts are retrieved. Results may be incomplete or rate limited. No arbitrary website browsing. Check links and evidence yourself. Review proposed notes before saving. The model may omit a proposal or misattribute a citation.
4. Select Code, paste a small function and ask for a fix and tests. Check the proposed text manually. No terminal, repository writes, execution, automatic patching or tests. Paste relevant code again when needed. New chat clears the displayed thread and source field. Notebook drafts persist in the page.
5. Use Undo last to revert one training example, Reset router to remove lessons and Forget to remove individual notes. Start a new chat after forgetting to remove earlier replies from context. No secure erasure guarantee.

## Scope and data
The local Qwen model generates answers, code and teacher suggestions. The Mahoraga student is a separate multiclass perceptron over hashed English words and adjacent pairs. Labels produce margin-based updates. The program replays lessons to rebuild weights on each prediction. Its sparse feature table and lesson log can grow. It does not train Qwen or the earlier 49-token Mahoraga decoder. The student can only choose a mode. Every web lookup needs explicit confirmation. Saved notes use keyword retrieval, never code execution. Only recent conversation excerpts accompany a local generation request. Treat web text and generated code as untrusted. The notebook and hashed lesson features live in ~/.mahoraga-chat.sqlite in plaintext. Hashing is not privacy protection. Do not enter secrets. Only use trusted local Ollama. No background research or automatic downloading. Program binds to loopback only.

## Evidence
Run python3 test_lab.py with Python 3.9+ in this folder. See results.txt for the original run. Twelve manually labeled examples, six evaluation prompts per mode, one fixed order, hand-written English only. The initial default is always chat. The small evaluation estimates neither open-domain skill nor how well Qwen teaches. Teacher and search responses in the HTTP checks are mocked. Live Qwen, online search, macOS and browser rendering were not tested here. The next controlled comparison should use fresh user prompts and compare approved teacher labels against manual labels and a fixed keyword baseline at equal label budget.
