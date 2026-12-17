# Catatan uji — 17 Des 2026

Perintah (dari folder proyek):
```
python3 -m py_compile contracts/milestone_verdict.py
python3 tests/test_logic.py
```
Hasil: `ALL TESTS PASSED (scoring, verdict bands, parsing, mark validation)`

Demo: `demo/index.html` dicek berisi alur judge + verdict + label simulasi
lokal (3.394 bytes). Buka di browser untuk menjalankan.

Belum diuji: deploy live di GenLayer Studio / genvm-lint — tool tidak
terpasang di lingkungan ini. Kontrak mengikuti pola resmi docs
(`gl.nondet.web.get`, `gl.nondet.exec_prompt(response_format="json")`,
`gl.vm.run_nondet_unsafe` leader/validator, TreeMap + dataclass storage,
runner ter-pin dari kontrak live di explorer-studio). Uji deploy di
Studio disarankan sebelum submit Portal.
