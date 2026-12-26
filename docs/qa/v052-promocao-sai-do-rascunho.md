---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: ad6989405766d23df8bb84082ddd7a8b0ce92607
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052, promoção sai do rascunho (PR 1807, E900.462, volta E900.432)

Reprovado por um bloqueante, de correção pequena: a promoção ainda passa, com rc 0, num caso em que o parecer da release está desatualizado. É o mesmo ponto do A1 da segurança (E900.460), reproduzido à parte. O resto da volta está certo.

- ci: ad6989405766d23df8bb84082ddd7a8b0ce92607 verde
  (check-runs do commit lidos por `gh api .../commits/<sha>/check-runs`: todos em success ou skipped, com `bateria (python 3.14)`, as 10 partes da suíte e os 6 jobs de mutação.)

## Achados

- A1 (bloqueante) scripts/promover-homolog.py:228 · com um estado local da cópia, o parecer da release desatualizado passa: `gh pr ready` da promoção, `--conferir-ref` e `--dry-run` saem com rc 0. Falta completar a guarda, com teste e mutante. Detalhe ao autor pelo Jarvis.

## Respostas

1. **Cada bloqueante está fechado, com teste que cai sem o conserto?** O prazo sob carga (review A2), sim. A homolog julgada pela referência local (review A1 e segurança A1), só em parte: os casos listados antes têm teste que cai na base; o do A1 acima passa. O meu parecer anterior não tinha bloqueante.
2. **A saída da junção tirou só o que era dela, sem perder prova?** Sim. `merge_de_pr` está idêntica à da base `385cc24ba`. Os 8 mutantes que saíram das specs (de 39 para 58 no total) são todos da junção e da leitura dos checks. `JuncaoRecusada` prova que a marca aprovada segue pedindo parecer no `gh pr merge`.
3. **A volta abriu algo novo?** Não achei. O `origin` desta cópia e o da cópia principal batem com o repositório do manifesto. O caso do A1 não nasceu nesta volta.
4. **Meus achados anteriores:** A1 (recusa cortada) fechado, por `test_a_recusa_diz_tudo_o_que_falta`; A2 (check sem nome) sem objeto, porque a leitura dos checks saiu.

## Afrouxamento real

**Sim.** O hook passa a aceitar do agente `gh pr ready promocao/<versão>`, que a base recusa, quando a conferência aprova. A junção, que ia além, saiu. O título do PR declara `[afrouxa-regra: R-CONFORMIDADE]`; o rótulo é do dono. O A1 aceita além do declarado.

## Critério → teste → resultado (só o delta)

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Promoção aprovada sai do rascunho | `Aprovada` | com e sem branch local | passou |
| Junção fora: o merge da promoção pede parecer | `JuncaoRecusada` | marca aprovada | passou |
| Julgada pelo que está no remoto | `RefsPeloNomeInteiro`; `Recusadas` (ref de mesmo nome, substituição, origin) | estado local da cópia | falhou (A1) |
| 40 s também com a máquina carregada; vencido recusa | `Prazo` | carga 0, 2,5 e 4,0 | passou |
| A recusa diz o que falta | `test_a_recusa_diz_tudo_o_que_falta`, `OQueFalta` | vários problemas; caractere de controle | passou |
| Nos projetos nada muda | `test_no_projeto_nada_muda` | `.forge/versao` | passou |

## Sonda do A1

Repositório de brinquedo, remoto local, `gh` falso; código mudado depois do parecer da release.

| Comando | Sem o estado local | Com o estado local |
|---|---|---|
| hook, `gh pr ready promocao/0.2.0` | rc 2 | rc 0 |
| `promover-homolog.py --conferir-ref <sha>` | rc 1 | rc 0 |
| `promover-homolog.py --dry-run` | rc 1 | rc 0 |

## Vermelho antes do verde

`bin/forge-testes --vermelho 9945de76586d7bd5b5450d49ab35c7d454cf6400 --modulos <módulo>`, um módulo por rodada; `head=e591f7022aad` é o commit revisado mais o parecer de segurança.

```
vermelho: base=9945de76586d head=e591f7022aad módulos=test_hook_promocao_sai_do_rascunho (restrito por --modulos)
contagem: não prova (passa na base)=19; prova (asserção)=11
vermelho: base=9945de76586d head=e591f7022aad módulos=test_promover_homolog (restrito por --modulos)
revertidos à base: changelog.d/v052-promocao-sai-do-rascunho.md, docs/hooks.md, docs/security/v052-promocao-sai-do-rascunho.md, hooks/_comum.py, hooks/parecer.py, scripts/promover-homolog.py
```

Em `test_promover_homolog` provam por asserção os 7 testes de `RefsPeloNomeInteiro` e `ContraMain.test_release_valendo_contra_a_main_passa_e_diz_o_comando`; nenhum teste dos dois módulos cai no head. Os que passam na base são de recusa ou de caminho aprovado, que a base já cumpria.

## Mutantes

`bin/forge-mutante --cobertura --base 9945de765…`: toda linha de guarda mudada sai `coberta`, e a única `isenta` (`scripts/promover-homolog.py`, a recusa de ref ausente) tem a justificativa aceita. A rodada local das 6 specs com `--base` não executou:

```
forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado
base=9945de76586d7bd5b5450d49ab35c7d454cf6400 mb=9945de76586d7bd5b5450d49ab35c7d454cf6400 rev=e591f7022aad2656838cf7ffaf81a7e464074f01
```

Vale o CI do commit revisado: `mutação (specs do diff)` em success nas 6 specs. Nenhum mutante declarado cobre o caso do A1.
