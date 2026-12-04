---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-i231-volta-bytes-conferidos
commit: f619e4347915a29fbd6fa558185b507471b8288d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, a contagem de voltas tira o próprio pelos bytes e pelo arquivo lidos (PR #1192, I-231, E1.268)

Primeira rodada, no head `f619e434`, contra a base `543de6cf`. O diff: `bin/forge-check` (+31 −21), `tests/test_volta_conta_pelo_historico.py` (+101 −2), a spec nova `tests/mutantes/v049-i231-volta-bytes-conferidos.json`, cinco specs v048/v0480 realinhadas, os ataques da segurança (`docs/security/ameacas/v049-i231-ataques.md`) e o fragmento `changelog.d/v049-i231-volta-bytes-conferidos.md`.

- ci: f619e4347915a29fbd6fa558185b507471b8288d verde

`gh pr checks 1192` no head `f619e434`: todos os jobs em pass, `instalação (python 3.14)` (e2e) incluso, e as 10 partes da suíte também. Ficam fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. Os `skipping` são os jobs de push na develop.

## O que foi conferido
1. **O sha vem dos bytes que o chamador conferiu.** A `conferir_volta` não calcula mais o sha de `texto.encode("utf-8")`. Ela recebe `sha_conferido`, e a `avaliar_brief` o calcula de `conteudo`, os bytes lidos (`bin/forge-check:10288`). Os três chamadores passam o `conteudo` que já tinham lido: `cmd_brief_conferir`, `cmd_brief_mensagem` (com o teto) e `cmd_brief_selar`. No `selar` com campos regravados, `conteudo` passa a ser `novo.encode()`, o mesmo buffer gravado. Sem `sha_conferido`, o próprio não sai da contagem, e a docstring diz isso.
2. **O próprio não é achado por uma segunda leitura do disco.** `Path(brief).resolve()` saiu. O próprio agora é `(st_dev, st_ino)` do mesmo descritor que leu os bytes (`ler_com_identidade`, `bin/forge-check:5353`). No `selar` que regrava, é a identidade do temporário que o `os.replace` leva ao nome (`regravar_brief`, `:11443`). Na `voltas_da_branch`, a identidade do selado relido sai do mesmo `fstat` que mede o teto. Por isso o selado acima do teto ou não lido fica com identidade `None` e cai antes, como sem prova. Sem identidade do chamador (`proprio=None`), nenhum selado lido bate, e a falha fica fechada. O `is_symlink()` continua (A1/S4 do #1127). Muda um caso: um link fixo (hard link) do selado fora de `docs/briefs/` passa a ser o próprio. São os mesmos bytes e o mesmo arquivo, e o sha tem de estar nos selos do nome. Não reabre o furo. O caso da cópia em outra pasta segue sucessor, e o terceiro passo do AT3 prova isso.
3. **Um comportamento só, dentro do teto (H1).** São 31+21 linhas de código em um arquivo. O que muda é de onde vêm o sha e a identidade do próprio, nada mais. O outro chamador da `voltas_da_branch` (`:5441`, sem próprio) ficou como estava.
4. **Testes.** `AtaquesDaContagem` cobre os AT1 a AT3 do parecer de ataques de ponta a ponta pelo `main()` (`brief selar` e `brief`), com a troca injetada antes da contagem e o ambiente limpo (`ambiente_limpo`, AR-4). Nenhum teste lê a fonte. `ProprioPelosBytesConferidos.contar` passou a usar a assinatura nova. `python3 -m unittest tests.test_volta_conta_pelo_historico tests.test_brief_volta_selada`: 32 testes OK em 55,5 s, com carga alta na máquina.
5. **Guardas e mutantes.** O diff muda duas linhas de guarda, `:5379` (teto) e `:5385` (identidade), e a chamada que passa o sha (`:10288`). `forge-mutante --cobertura --base 543de6cf`: as duas guardas estão cobertas e declaradas. `--conferir --base 543de6cf`: todos os trechos estão no lugar. Rodei os mutantes com 1 processo, e todos morreram: v049 M1 (`:5385`), M2 (`:5379`) e M3 (`:10288`); v048-volta-sha-dos-bytes M1 (`:5386`) e M2 (`:10288`).
6. **As specs v048/v0480 realinhadas provam o mesmo.** Cada `de` trocou só `arq.resolve()` por `identidade` e `os.fstat(f.fileno())` por `st`. Cada `para` tem o mesmo efeito de antes (tirar a guarda, tirar o `is_symlink`, trocar `<=` por `<`, tirar os selos). A M2 de `v048-volta-sha-dos-bytes` trocou de teste, de `ProprioPelosBytesConferidos` para `VoltaSelada.test_volta_selada_reconferida_nao_e_sucessora_de_si`. A troca é necessária: o teste unitário agora passa o sha direto e não mataria o mutante no chamador. Rodei só os ids editados, e todos morreram: M8 (`:5381`), M9 e M10 (`:5379`), M3 e M5 (`:5385`), M6 de `v048-volta-selada` (`:5633`) e M19 de `v0480-g1-1-uma-volta-3` (`:5385`).
7. **Regras.** `R-CUSTO`: nada que custe. `R-NEUTRO`: nada de projeto. O fragmento do changelog descreve a mudança. Os commits seguem Conventional Commits em português, com a etapa citada.

## Achados
- A1 (recomendado) tests/mutantes/v049-i231-volta-bytes-conferidos.json:16 · M2 repete a M10 de v048-volta-conta-pelo-historico-2.json: mesmo de, mesmo para e mesmo teste. Roda duas vezes o mesmo mutante sem provar nada a mais; vira cartão para tirar a duplicata.
- A2 (recomendado) tests/test_volta_conta_pelo_historico.py:323 · O AT2 depende do escalonamento da thread: assertGreater(leram_o_a_mao, 0) falha se nenhuma das até 40 rodadas ler o à mão, e o teste gasta até 10 s. Vira cartão: medir se oscila no CI ou forçar uma leitura do à mão.

## Parecer
**Aprovado** no head `f619e4347915a29fbd6fa558185b507471b8288d`. A `conferir_volta` usa o sha dos bytes que o chamador conferiu. O próprio é a identidade do arquivo lido, sem segunda consulta ao caminho. A mudança é um comportamento só, dentro do teto, e as specs v048/v0480 realinhadas seguem matando os mesmos mutantes. O CI do head está verde. A1 e A2 são recomendados e viram cartão depois do merge.
