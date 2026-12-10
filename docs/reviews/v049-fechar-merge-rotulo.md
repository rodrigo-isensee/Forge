---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-merge-rotulo
commit: dd985ff72cde5b02d46f3f0eb0029cfb87fb78d5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.487, PR 1223, correção D1 do forge-fechar: o merge espera o mergeStateStatus CLEAN)

Instância diferente do autor (entrega E1.478), numa cópia de revisão própria (`forge-copia clone --revisao`), em paralelo com o QA e a segurança no mesmo head.

## Escopo lido
- Diff `de668e08..dd985ff7`, um commit (`fix(fechar): ...`, Conventional Commits em português): `bin/forge-fechar` (+32/-3), `tests/test_fechar_ready_espera_catraca.py` (+102, 8 testes), `tests/test_fechar.py` (+2, gh falso base devolve CLEAN), `tests/mutantes/v049-fechar-merge-rotulo.json` (novo, M1 a M8), M8 e M9 das specs `v049-fechar-ready-espera-catraca*.json` realinhados, fragmento `changelog.d/v049-fechar-merge-rotulo.md`.
- Tamanho (H1): 35 linhas de código mudadas, um comportamento; dentro do teto de 150.

## Checklist
1. Pedido (E1.478, D1 com A1.1 a A1.5), conferido no código:
   - A1.1 só CLEAN exato segue: o `case` casa a linha inteira `"CLEAN $remoto_sha"` (`bin/forge-fechar:1322`); `clean`, `CLEAN\nX`, vazio, `null`, DIRTY, BEHIND, UNSTABLE, HAS_HOOKS e DRAFT caem no `*)` e param sem merge.
   - BLOCKED e UNKNOWN esperam (`:1323`), relendo a cada `--intervalo`.
   - A1.3 e A1.4: estado e `headRefOid` lidos juntos pelo número guardado (`pr view "$pr_n"`, só leitura, pelo `ler` com repetição); head diferente do conferido (`:1319`) e leitura que falha (`:1316`) param sem merge, com o último estado lido na mensagem.
   - A1.5 prazo: `--espera` contado do início da função (`:1326`), para sem merge com o último estado.
   - A1.2 a espera vem antes da releitura final: `esperar_merge_liberado` (`:2512`) e logo depois `ler_pr_antes_do_merge` e `conferir_base_no_merge`, fora do bloco do rascunho, então valem também para o PR já pronto; a janela do A1 do PR 1207 não reabre.
   - Sem laço no merge: o `mesclar_direto` (`:2519`) segue fora da função e chamado uma vez; o merge que falha só relê o estado.
   - `mesclar_direto` (`:1243`) segue preso ao head (`--match-head-commit "$remoto_sha"`), sem `--auto` nem `--admin`; o `corpo_do_merge` só leva `--body`. O diff não toca a função.
   - `mesclado_por` preenchido (merge feito por outro no `reler_apos_ready`) pula a espera e as releituras, como antes.
2. Regras: fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok; `R-VERIFY` e o FECHAR-SEM-AUTO-MERGE intactos.
3. Legível: função curta com o comentário de contrato (FECHAR-MERGE-ESPERA-CLEAN) na mesma entrega; o estado lido é saneado (`\n` vira `\\n`) antes de ir à mensagem.
7. Testes: os 8 testes novos cobrem BLOCKED→CLEAN, rascunho com UNKNOWN→CLEAN lido depois do pronto, prazo esgotado, a lista de estados fora (por `subTest`), CLEAN de outro head, leitura que falha, recusa do merge após CLEAN sem repetição e a base que anda durante a espera (releitura do 6a). O gh falso recusa o merge fora do CLEAN, como o GitHub do PR 1221. Guardas do diff com um mutante cada (M1 a M8), cada um com teste do ramo de falha por comportamento, não por leitura da fonte. Os M8 e M9 antigos seguem as releituras movidas (o `de` antigo não existe mais no arquivo).
9. Commit único, mensagem clara.
11/12. O gh falso casa `--json mergeStateStatus,headRefOid` exato, a mesma consulta do script; sem teste de ausência novo.

## Verificações
- Teste que cai antes: com o `bin/forge-fechar` da base `de668e08` na cópia de revisão, `test_merge_espera_o_estado_sair_de_blocked`, `test_blocked_ate_o_fim_da_espera_para_sem_merge` e `test_base_anda_durante_a_espera_do_estado_rele_o_6a` → `FAILED (failures=3)`, com `base branch policy prohibits the merge` e `parou no passo 6: o merge falhou` no stderr (o defeito do PR 1221); arquivo restaurado, árvore limpa.
- Testes afetados no head: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_fechar_ready_espera_catraca tests.test_fechar` → `Ran 134 tests in 205.416s`, `OK`.
- `shellcheck bin/forge-fechar` → sem saída, rc=0.
- Mutantes: não rodados nesta máquina (brief).
- ci: dd985ff72cde5b02d46f3f0eb0029cfb87fb78d5 verde
- `gh pr checks 1223` no head dd985ff7 (run 47525337016, PR em rascunho): suíte 10/10, bateria (pareceres, passos, python 3.14, verificações longas, suíte verde falta parecer), instalação, teto de pulados, árvore já provada, catraca e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, à espera do parecer.

## Achados
- A1 (recomendado) bin/forge-fechar:2517 · o comentário FECHAR-SEM-AUTO-MERGE diz "só depois de checks_do_head_verdes"; agora o merge vem também depois do CLEAN de esperar_merge_liberado; vale citar a espera no comentário, e no da linha 1247 (ler_pr_antes_do_merge roda também depois dela).

## Parecer
Aprovado. A correção faz o que o D1 e os ajustes A1.1 a A1.5 pedem, com o merge ainda único, preso ao head e sem `--auto` nem `--admin`; os testes novos caem na base pelo mesmo erro do PR 1221 e passam no head. O A1 é só de comentário e vira cartão depois do merge.
