# Diagnóstico: bateria (pareceres) ainda fica vermelha por espera de revisão (v048 E14.285)

Só leitura fora deste arquivo. Base: `origin/develop` em `0c14584f`. Pedido do dono de 29/11 (causa 1 da análise de 28/11).

## Resumo
- A espera **pura** já é amarela (#948): falta o parecer, ou o reprovado é de commit que o código já passou (E14.2). Prova: run 46244626109, job pareceres `success` com a saída `espera`.
- O que ainda sai vermelho é o job `bateria (pareceres)` com **rc 1** quando, ao lado da espera, há um parecer `reprovado` **sobre o código de agora**. A linha que faz isso é `linha_de_espera` em `tests/catraca.py:2100-2106` (só aceita como espera o `reprovado` cujo caminho está em `velhos`), somada a `defeitos = [v for v in outros if not any(c in v for c in velhos)]` em `tests/catraca.py:2189`. O workflow só sai verde com rc 3 (`[ "$rc" = 3 ] || exit "$rc"`, `.github/workflows/ci.yml:618`), então todo rc 1 vira `fail`.
- O #990 não cobre isso: mexeu só no ramo do rótulo (`catraca (conferência)`, arquivo protegido sem a marca no título). O #948 criou o rc 3 só para "sem parecer" e "commit desatualizado", e o E14.2 acrescentou o reprovado velho. O reprovado atual ficou de fora **de propósito**: `test_reprovado_do_codigo_de_agora_segue_1` e `test_reprovado_velho_com_outro_reprovado_atual_sai_1` (`tests/test_catraca.py:4769-4785`) o fixam em rc 1.

## Rodadas lidas
| PR | run / sha | pareceres | motivo no log |
|---|---|---|---|
| 995 | 46245177650 / `0415e430` | failure (rc 1) | review ausente (espera) **e** `docs/security/v048-protocolo-vazio.md` reprovado com `commit: 7e09b1b8` = o código atual (só o commit do parecer veio depois). Linha `docs/security/...: parecer: o último parecer não é aprovado (R-SEGURANCA)`, sem o sufixo "(espera: só falta o parecer)". |
| 996 (E14.184, branch `v048-git-neutro`) | 46245481821 / `02a0b4db` | failure (rc 1) | review e segurança ausentes (o log traz "(espera: só falta o parecer)") **e** `R-QA: parecer que não aprova: docs/qa/v048-git-neutro.md (reprovado)`, commit `86cfe853` = código atual. A linha de QA vem de `nao_aprovam` (`outros`) e conta como defeito. |
| 996 | 46244626109 / `86cfe853` | success + `espera` | só review ausente: a espera amarela funcionou (contraprova). |
| 1000 | 46246138322 / `e2d90cc6` | success | **não é espera**: `bateria` falhou por `PARTES: failure` (suíte parte 4/5 vermelha, defeito de teste). O pareceres passou. |
| 999 | runs de `66a1c733` e anteriores | success / cancelled | sem pareceres vermelho; os `cancelled` são runs obsoletos do `concurrency`. |

Observação: nos dois vermelhos de pareceres o reprovado é do parecer que o revisor acabou de commitar na branch; o próprio commit do parecer dispara a rodada que fica vermelha. Não houve `fail` de pareceres por "ausente" puro depois do #948.

## Por que o #948 e o #990 não cobriram
1. #948: rc 3 só quando **todas** as linhas de `cmd_pr` casam `LINHA_DE_ESPERA` (ausente ou `commit: desatualizado`). Uma linha `parecer: o último parecer não é aprovado` não casa, e qualquer linha de `nao_aprovam` fora de `velhos` entra em `defeitos`.
2. E14.2: ampliou para o reprovado de commit já ultrapassado (`veredito ... "mudou depois do parecer"`), mas manteve o reprovado do código atual como defeito.
3. #990: só o ramo do rótulo no modo catraca; não toca `--modo pareceres`.

## Conserto mínimo proposto (um comportamento)
**Decisão do dono necessária antes do código:** o reprovado do código de agora hoje é vermelho por decisão do E14.2 (testes acima). Para a ordem "bateria nunca vermelha por espera de revisão", o reprovado cujo `commit:` é o código atual passa a ser **espera da correção do autor** (rc 3, amarelo, ainda barrando o merge). Defeito real segue vermelho: commit inexistente ou só de parecer (AQ-5), parecer forjado, `autoria`, `riscos-aceitos` sem aceite, partes vermelhas, API fora do ar, check `bateria` já verde no head. Se o dono preferir o vermelho do reprovado atual, o conserto é nenhum e o diagnóstico acima fecha o caso.

Comportamento: "parecer reprovado sobre o código atual, sem outro defeito, sai rc 3 (espera)".

- Código: `tests/catraca.py` (cerca de 25 linhas). Em `pareceres_que_nao_aprovam`, o `reprovado` cujo `veredito_do_parecer(... aprovado ...)` é vazio (o commit do parecer é o código atual) entra no mesmo conjunto `velhos` (renomear para `esperam`); `linha_de_espera` e `defeitos` já o tratam como espera. Commit inexistente ou só de parecer continua fora (guarda AQ-5).
- Testes em `tests/test_catraca.py`: inverter `test_reprovado_do_codigo_de_agora_segue_1` para `ESPERA` (vermelho na base: hoje devolve 1) e `test_reprovado_velho_com_outro_reprovado_atual_sai_1` (dois reprovados esperam, rc 3); manter vermelhos `commit_inexistente` e `só de parecer`; teste novo "reprovado atual mais defeito de código sai 1".
- Mutante de cada guarda nova (`bin/forge-mutante`): trocar o aceite do veredito vazio por `False`; tirar o teste de `desatualizado`; ambos devem derrubar os testes acima. Conferir com `python3 -m unittest tests.test_forge_mutante.ConferirTodas`.
- Fragmento: `changelog.d/v048-bateria-espera-reprovado-atual.md` (tipo `fix`).
- **Arquivo protegido:** `tests/catraca.py` é do portão e a mudança afrouxa o critério de vermelho: o PR leva `[afrouxa-regra: ordem do dono 29/11, F1-ESPERA-NAO-E-VERMELHO]` no título e pede o rótulo `afrouxa-regra` (R-CONFORMIDADE; ADR 0003 item 1). O `ci.yml` não muda (o rc 3 e o nome do agregador já existem), então nenhum workflow é tocado e o token do bot basta.
- Risco: o amarelo esconde a diferença entre "falta o review" e "o revisor reprovou". Mitigação: a linha `catraca: espera (...)` do log e do resumo diz "reprovado: o autor corrige".

## Observações
- QA reprovado conta na `develop` embora o QA só seja exigido na `homolog` (docstring de `pareceres_que_nao_aprovam`: "QA na `develop` inclusive"): intencional, não alterar neste passo.
- Nenhum rerun feito; as leituras foram só `gh run view` e `gh run list`.
