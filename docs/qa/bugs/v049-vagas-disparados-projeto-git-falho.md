# Bug: ler_disparados devolve [] em projeto com git falho

- Status: fechado no head 068cad8f (guarda e_clone_do_forge, testes S1 e T12 de projeto)
- Severidade: alta (a lista parcial faz o brief em voo parecer pronto e leva a disparo dobrado no H1b).
- Responsável sugerido: o autor da entrega (bin/forge_disparados.py).
- Ambiente: head 4d4aacc2, raiz de projeto (sem `.claude-plugin/plugin.json`), `.git` como arquivo com `gitdir:` inexistente.
- Passos: `D.ler_disparados(raiz, [("docs/briefs/x.md", "a"*64, [])], set())`.
- Esperado: `None` (dúvida, ataque 9 do desenho).
- Obtido: `[]` (`arquivo_de_estado` cai em `copia_principal()` da raiz da worktree, o `agentes.json` some, estado vazio).
- Evidência: execução local com `python3 -B`, saída `[]`; `bin/forge_disparados.py:47`; `hooks/agentes.py:1097-1099`. Falta teste de projeto com git falho (T11 e T12 só no clone do Forge). Mesmo achado do parecer de segurança (A1).
