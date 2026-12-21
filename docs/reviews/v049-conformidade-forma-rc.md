---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-forma-rc
commit: 20afb4ca5eccd61cd7466f272db5a194e1d5dcec
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3093, PR 1621, forma F-rc)

Primeira rodada deste portão na branch; diff lido: `4b9cdc02..20afb4ca` (hooks/conformidade.py +63, 2 fixtures renomeadas de `-bloqueia` para `-libera`, 4 specs de mutante, tests/test_hooks_conformidade_formas.py, fragmento do changelog).

## Afrouxamento real (R-CONFORMIDADE)
O afrouxamento real é só o declarado. A única mudança de decisão está em `hooks/conformidade.py:2865`: com o achado igual a `$?`, no nível 0 e com `rc_so_impresso` verdadeiro, o achado passa a ser o de `construcao_nao_modelada` sobre a linha com o `$?` trocado por `0`. A linha então decide como a mesma linha com o rc literal; as demais checagens (R-MAIN, R-VERIFY, papel, marca) seguem sobre o comando original. Sondas no hook, base `4b9cdc02` contra head `20afb4ca`, no mesmo repositório temporário do teste:

- S1 a S7 e S11 (ataques da segurança, `docs/security/v049-conformidade-forma-rc-ataques.md`): recusa (2) nos dois lados; também `alias echo=...; echo rc=$?` na mesma linha.
- S8 a S10 (alias sem `$?`): passam (0) nos dois lados; é o A2 fora do delta, sem mudança neste PR.
- As 2 fixtures (`git push origin melhoria/x; echo rc=$?` e `git add docs/reviews/x.md && git commit -m x; echo rc=$?`): base 2, head 0; é o aceite declarado.
- O que mudou de recusa para passa: `... | tail -2; echo rc=$?`, `echo rc=$? | tail -1`, `printf 'rc=%s\n' $?` e `gh pr merge 12; echo rc=$?` (qa e security); cada uma tem a linha de controle com `rc=0` passando (0) já na base. Nenhuma linha passa no head sem que a irmã com o rc literal passe na base.
- Seguem recusadas no head: `git push origin main; echo rc=$?` (R-MAIN), `echo rc=$? && git push origin main` (R-MAIN), `--no-verify` (R-VERIFY), função com push para main (R-MAIN), `IFS=`, `exit $?`, `[ $? -eq 0 ]`, `echo $?>f`, `echo rc=$?*`, `echo rc=$? | sh`, `printf -v`, `${?}`, `$$?`, `echo rc=$? $HOME` (agora pelo `$HOME`, da reconferência) e `bash -c`.

## Regex compiladas no uso (E1.3101)
As regex decidem igual. O commit `20afb4ca` só troca `re.compile(p).m(s)` por `re.m(p, s)` sem flag nenhuma, e o `frozenset` por uma tupla de strings (a pertença dá o mesmo resultado). Diferencial em processo entre `f8d4738f` e `20afb4ca`: `rc_so_impresso`, `trechos_do_rc`, `eco_do_rc` e `leitura_do_rc` comparadas em 167165 linhas (as strings do teste, as mesmas com a ação na frente, as sondas S e 200000 linhas aleatórias de um alfabeto de 44 pedaços do shell): 0 diferenças. As specs `-2` e `-3` acompanham o texto novo da guarda, linha a linha.

## Checklist
- Escopo: faz o que a E1.3070 e a E1.3101 pedem, nada além; o teto do corpus voltou sem subir o teto (`tests/apoio_volta_unica.py` intocado).
- Tamanho: 63 linhas de código no item, dentro do H1.
- Leitura (praticas.md): nomes e funções pequenas, cada uma com uma regra (R2 a R5) e docstring; `fora_de_aspas` não duplica `sem_aspas` nem `aspas_de_fora_literais`, que têm outro propósito.
- Guardas: as linhas de guarda novas têm mutante declarado nos 4 arquivos `tests/mutantes/v049-conformidade-echo-rc*.json` (25 mutantes); os 4 jobs de mutação do CI no head passaram (vale como prova, ordem do dono).
- Teste do item: `python3 -I tests/test_hooks_conformidade_formas.py`, 16 testes OK em 24 s.
- Changelog com `[afrouxa-regra: R-CONFORMIDADE]`; o título do PR traz a marca.

## Parecer
Aprovado. O afrouxamento é só o declarado (a forma F-rc decide a linha como a linha com o rc literal), S1 a S11 seguem como antes, as 2 fixtures passam, e a compilação no uso não muda nenhuma decisão.

- ci: 20afb4ca5eccd61cd7466f272db5a194e1d5dcec verde
<!-- gh pr checks 1621: tudo verde fora catraca (espera o rótulo do dono) e bateria (espera parecer) -->
