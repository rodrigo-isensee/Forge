### Alterado
- Gerador único dos derivados no `forge-testes --regerar` (GERADOR-UNICO-JUNTAR-REGERAR, v048 E14.1074): quando o diff toca a fonte de um derivado (bin/, hooks/, scripts/ ou tests/hooks/), o `--regerar` chama o `scripts/gerar-derivados.py`, que regera os dois índices; a lista fechada passa a ser a do gerador único da cópia da ferramenta, nunca a do cwd.
