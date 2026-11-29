---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-regex-locale-ancora
commit: 8940576938644108ae19af31ea8dde19a5716633
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048-regex-locale-ancora (PR #980, 1ª rodada, E14.85)

1ª rodada completa no head 89405769 (base develop 8c29c299). Diff: `tests/apoio_locale.py` (novo), `tests/test_pre_push_trava.py`, `tests/mutantes/v048-regex-locale-ancora.json`, `changelog.d/v048-regex-locale-ancora.md`. Só testes; nenhum hook, script, workflow ou controle do Forge muda.

## Gatilhos
Gatilhos: teste de guarda da saída do hook pre-push (C-14, texto da trava limitado e sem caractere de controle em tests/test_pre_push_trava.py:617).

## Detalhe dos achados
**Pergunta do brief: a expressão esconde saída real do hook que o teste deveria ver?** Não. `AVISO_DE_LOCALE` (tests/apoio_locale.py:10) só é aplicada em tests/test_pre_push_trava.py:630, antes de medir `\x1b` e o tamanho do stderr da fila. Agora ela exige o começo da linha, um programa sem espaço, `: line N: warning: setlocale: LC_X: cannot change locale (` e só então consome o resto da linha. A versão anterior (`^.*: line \d+: warning: setlocale: .*`) aceitava qualquer prefixo e qualquer cauda; a nova é estritamente mais restrita, logo não cria nenhum caminho novo para apagar texto do hook. A carga que o teste grava na trava (`\x1b]0;x\x07 \x1b[2J` + 1 MiB de `A`, :623) não tem esse formato, então nenhuma linha dela, mesmo que o hook deixasse vazar sem sanear, seria removida antes da medição.

**Sonda local** (aviso real do bash, não uma cópia escrita à mão): um script com `LC_ALL=xx_YY.UTF-8` que também imprime `pre-push: line 9: warning: setlocale: imitado`. A saída tem `<caminho>/p.sh: line 2: warning: setlocale: LC_ALL: cannot change locale (xx_YY.UTF-8): No such file or directory`, e `AVISO_DE_LOCALE.sub` tira só essa linha; a imitação fica.

**Direção da falha:** um caminho de cópia com espaço não casa `^\S+` e o aviso fica na medida. O teste fica vermelho, mas nada passa sem ser visto (falha segura); o CI tem o locale e não emite o aviso.

**Arquivo de apoio novo (fora da lista do brief): necessário.** `bin/forge-mutante:490` recusa mutar arquivo que casa `TESTE` (bin/forge-mutante:142, `tests/test_*.py`). Sem mover a expressão para `tests/apoio_locale.py`, RLA-M1 e RLA-M2 não teriam alvo. O módulo é autocontido (só `re`), sem efeito na importação.

**Verificação no 89405769:**
- `python3 -m unittest tests.test_pre_push_trava.AvisoDeLocale -v`: 3 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-regex-locale-ancora.json`: RLA-M1 `morreu` e RLA-M2 `morreu` (tests/apoio_locale.py:10). M1 volta ao prefixo livre (`^.*`), M2 à cauda livre; cada um é morto pelo teste que a spec declara.
- ci: 8940576938644108ae19af31ea8dde19a5716633 verde

CI no head exato (run 46187979092, pull_request; Catraca 46187979156): verdes as suítes partes 1/5 a 5/5, `bateria`, `bateria (pareceres)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `instalação (python 3.14)`, `teto de pulados (python 3.12)`, `árvore já provada na develop`, `catraca` e `catraca (conferência)`.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, a sonda local acima, unittest e forge-mutante; shellcheck presente, sem shell no diff. Lacunas: gitleaks, zizmor e actionlint ausentes no PATH (não instalados, R-CUSTO); nenhum workflow nem segredo no diff.
