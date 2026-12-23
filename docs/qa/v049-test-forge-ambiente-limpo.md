---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-test-forge-ambiente-limpo
commit: 84f8f617fa796fff3c99e1eef54df2598b8e24fa
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, `tests/test_forge.py` sem o git herdado (E1.3534, PR 1695)

Revalidação da volta 1 (E1.3586) do parecer da etapa E1.3575. Base `d019399acbbfcab740b38b198d5b1241c8bda379`. O diff do PR segue sendo `tests/test_forge.py` e um fragmento de changelog.

- ci: 84f8f617fa796fff3c99e1eef54df2598b8e24fa verde

CI: run 51451602194, no merge do head com a develop `ea1542fe905389bed399e345663bee0bec2d1bc9`. Catraca: run 51451638519, verde; o run anterior do mesmo sha (51451602131) falhou e foi substituído por ele.

**Afrouxamento real: não.** O delta não tira asserção, teste nem item de `tests/config.json`. O piso de 18 virou o atributo `MINIMO`, com o mesmo valor; só o teste novo o baixa para 1, dentro do próprio `with`. A troca de `setUpModule` e `tearDownModule` por funções vazias vale só enquanto a suíte de dentro roda.

## Achados

- A1 (recomendado) tests/test_forge.py:9385 · a leitura por ast deixa passar `env=os.environ.copy()`, `os.environ | {...}`, `sem_manutencao()`, `env=com_gh_falso()` e `from subprocess import run`; nenhuma dessas formas herda hoje no arquivo, mas a chamada nova assim não reprova.

## Revalidação

Delta lido (`forge-check parecer delta`): `3cf49d6242c5bedb1aaacb1bd41e1dde00257170..abecdb74d0ea5a4a132289dbb906aed87164ae4d`; no domínio, só `tests/test_forge.py`. `tests/guarda_git.py` não mudou.

**A2 (era bloqueante): resolvido.** O `tearDownModule` de fora volta a comparar com a foto do começo. Repeti o procedimento da 1.ª rodada com invólucros nas duas funções, a suíte de dentro com todos os casos de `MUDADOS` e uma sujeira gravada no `.git/config` de uma cópia descartável:

| Head | Sujeira antes ou depois do teste da isca | Obtido |
|---|---|---|
| `3cf49d6` (sem o conserto) | nas duas ordens | 0 erros; o `tearDownModule` de fora roda sem estado |
| `84f8f61` (com o conserto) | nas duas ordens | 1 erro em `tearDownModule`; o estado está guardado |

**O teste novo cai sem o conserto e passa agora: sim.** `test_a_suite_de_dentro_nao_cala_a_guarda_do_config`, em cópia descartável do head. `forge-testes --vermelho` não se aplica, porque o conserto está no próprio arquivo de teste.

```
== head com o conserto: rc=0   Ran 1 test   OK
== sem sem_guarda no with: rc=1        FAIL [S1], FAIL [S2]   FAILED (failures=2)
== só setUpModule trocada: rc=1        FAIL [S1], FAIL [S2]   FAILED (failures=2)
== só tearDownModule trocada: rc=1     FAIL [S2]              FAILED (failures=1)
config da cópia igual: True
== classe FerramentaSemGitHerdado no head: rc=0   Ran 4 tests   OK
```

As três variações são a mutação à mão das linhas mudadas do conserto (o pedido é só de teste, sem spec em `tests/mutantes/`): todas morrem.

**Teste pulado a mais no CI: nenhum.** 1 pulado no run 51451602194, o mesmo de antes (artefato `pulados-doze-5`: `test_pre_push_trava.PrePushTrava.test_duracoes_de_outro_dono_nao_e_tocado`), fora do `test_forge`. As 10 partes saíram `OK`, com 12070 testes somados, e `teto de pulados` verde.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a suíte de dentro não cala a guarda do `.git/config` comum (A2) | `test_a_suite_de_dentro_nao_cala_a_guarda_do_config` | sujeira antes, depois e ausente | cai sem o conserto, passa no head |

## 1.ª rodada (head `3cf49d6`, reprovado)

Os critérios de E1.3534 foram provados na 1.ª rodada (commit `5c0728f75` deste arquivo), fora do delta:

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| toda chamada a ferramenta recebe `env=` sem `GIT_*` | `test_nenhuma_chamada_deste_arquivo_herda_o_ambiente` | chamada sem `env=` e cópia inteira do `os.environ` | caiu na base, passou no head |
| `GIT_DIR` de quem roda a suíte não chega à ferramenta | `test_com_git_dir_de_isca_passam_e_a_isca_nao_muda` | repositório isca intocado | caiu na base, passou no head |
| a leitura acusa as formas declaradas | `test_a_leitura_acusa_cada_forma_de_herdar` | 7 formas que caem, 4 que passam | passou no head; ver A1 |

**Permissões e acessibilidade:** n/a (não há tela nem controle de acesso no diff).
