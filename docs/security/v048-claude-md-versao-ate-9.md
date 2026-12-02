---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-claude-md-versao-ate-9
commit: 5ba421cec2b7b6b3d9c903c74f2ab9a393587602
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 E14.1329 (proposta em patch da regra de versão no `.claude/CLAUDE.md`), 1ª rodada

Lido: `268766eab..5ba421ce` inteiro (um arquivo, `docs/propostas/v048-claude-md-versao-ate-9.patch`) e, fora do diff, as duas fontes que o texto novo cita: `bin/forge-contador:6` e `:74` (corte no .9) e `bin/forge-changelog:206` (recusa do patch acima de 9).

- ci: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)

Gatilhos: texto de regra em arquivo travado (`.claude/CLAUDE.md`), aplicado pelo dono.

## Conferência
- Escopo do patch: `git apply --stat` numa cópia da árvore fora do repositório (`git archive` do head em `$TMPDIR`) dá só 3 arquivos: `.claude/CLAUDE.md` (1 linha trocada), `changelog.d/v048-claude-md-versao-ate-9.md` (novo) e `tests/test_changelog.py` (+9, um teste novo). Nada de hook, workflow, `bin/`, `tests/config.json` nem outro arquivo de regra; o arquivo travado não foi escrito em nenhuma cópia do repositório.
- Não afrouxa: na linha `- **Versão:**` nada sai; entra só o trecho do corte (`até X.Y.9 e, depois de X.Y.9, X.(Y+1).0`, com o ID `VERSAO-PATCH-ATE-9`) e a vírgula antes de "melhoria compatível" vira ponto e vírgula. Seguem intactos: subir a versão em toda mudança que chega à `main`, minor, major, entrada no `CHANGELOG.md`, conferência do CI, fragmento por PR e release que junta os fragmentos. Nenhum trecho de `invariantes` (`tests/config.json`) aponta para essa linha.
- O texto bate com o código: o contador calcula o corte (`bin/forge-contador:74`) e o release recusa patch acima de 9 (`bin/forge-changelog:206`), como o parecer `docs/security/v048-versao-ate-9.md` já conferiu.
- Teste novo: com o patch aplicado, `tests.test_changelog` passa (102 testes); revertendo só o `.claude/CLAUDE.md`, o teste novo falha (3 subtestes), então guarda o texto.
- Sem caractere invisível, de direção ou de controle no patch (busca por U+200B a U+200F, U+202A a U+202E, U+2066 a U+2069, U+FEFF, tabulação e CR: 0 ocorrências).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das fontes citadas, `git apply` em cópia fora do repositório, teste afetado. Ausentes no ambiente (lacuna, não instaladas): gitleaks, semgrep, osv-scanner, zizmor; o delta não toca workflow, dependência nem segredo.
