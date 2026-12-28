# Extension Ambiguity Register

| Suffix | Known interpretations | Registry policy |
|---|---|---|
| `.mm` | Objective-C++ source; other project/tool modeling meanings | Separate records; source context decides. |
| `.d` | D language and unrelated formats | D is verified; suffix alone is insufficient. |
| `.g` | ANTLR v3 and other grammar tools | Record generator and version. |
| `.nl` | Unrelated tools and informal natural-language specs | Provisional until producer is known. |
| `.il` | Textual .NET IL in relevant toolchains; other meanings | Record producer/runtime. |
| `.clt` | User-referenced but unresolved | Preserve as provisional; do not invent expansion. |

Never infer identity from a suffix alone. Prefer source repository, toolchain, headers, metadata, and a minimal example.
