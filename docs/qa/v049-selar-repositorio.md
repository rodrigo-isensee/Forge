---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 6af084272818d8fb7da9ab6f02ff1097c25c4fa8
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 selar-repositorio, revalidação da volta 5 (E1.2555, PR 1558)

Delta 3170880d..6af08427 (`forge-check parecer delta`): `bin/forge-check` (`copia_fora_do_sha` passa a comparar a linha inteira da cópia com o molde de `linha_da_copia_local`, por `fullmatch`, com o `git -C` literal do `Repositório:`), `tests/test_selo_repositorio.py` e `tests/mutantes/v049-selar-repositorio-5.json`. Nada fora disso se relê.

Reprovado por um defeito provado fora do código novo: a mesma mudança apaga a linha `if shas - {sha} or sufixos - {sha[:12]}:` e deixa duas mutações da spec `-4` apontando para ela. O CI do head ficou vermelho por isso (catraca de AR-12 e job da spec `-4`).

- ci: 6af084272818d8fb7da9ab6f02ff1097c25c4fa8 vermelho

`gh pr checks 1558` no head (run 49820807291, `headSha` igual ao Revisar-sha): vermelhos `suíte (python 3.12, parte 6/10)`, `mutação (specs do diff)` da spec `-4` e `bateria`; o resto verde, inclusive as specs sem sufixo, `-2`, `-3` e `-5`, suíte 1 a 5 e 7 a 10, bateria (passos, pareceres, python 3.14, verificações longas), instalação e catraca (conferência). Pendente só `catraca (espera rótulo)`.

## Achados
- A1 (bloqueante) tests/mutantes/v049-selar-repositorio-4.json:26 · duas mutações dessa spec (a segunda, logo abaixo) têm o `de` `if shas - {sha} or sufixos - {sha[:12]}:` fora da fonte: o commit que reescreveu a linha não alinhou a spec (AR-12). CI vermelho: parte 6/10 e job da spec -4 (exit 2). Alinhe ao novo `if any(not molde.fullmatch(...))`.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Espaço antes da crase de fecho no `worktree add` reprova | test_s10_espaco_antes_da_crase_reprova | token solto da crase | passou (vermelho na base) |
| Linha sem a crase de fecho reprova | test_s11_linha_sem_crase_de_fecho_reprova | fim da linha | passou (vermelho na base) |
| Outro comando depois do sha reprova | test_s12_outro_comando_depois_do_sha_reprova | último argumento que não é o commit-ish | passou (vermelho na base) |
| Sufixo `-parecer-` apagado reprova | test_sufixo_parecer_apagado_reprova | conjunto de sufixos vazio | passou (vermelho na base) |
| `git -C` diferente do `Repositório:` reprova | test_git_c_diferente_do_repositorio_reprova_na_funcao | `git -C` literal | passou (vermelho na base) |
| Texto a mais no fim da linha reprova (linha inteira, não prefixo) | test_texto_a_mais_no_fim_da_linha_reprova | fim da linha | passou (controle: passa também na base; o mutante `fullmatch` por `search` o prova) |
| A2, A5, S1, S2, S7 a S9 seguem reprovando; o brief gerado sem edição passa | test_s1, test_s2, test_s7, test_s8, test_s9, test_gerar_grava_a_linha_e_o_selo_fica_em_dia | grafia do sha, linha canônica | passou (todos H=ok no módulo inteiro) |
| Toda spec de mutante confere com a fonte | test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes | `de` presente na fonte | FALHOU (A1), no CI e na cópia |

## Provas
- Vermelho antes do verde: `bin/forge-testes --vermelho 3170880d91f12c97be2c15d88db10c4b873e76f0 --modulos tests.test_selo_repositorio`, rodado por mim: `vermelho: base=3170880d91f1 head=6af084272818 módulos=test_selo_repositorio (restrito por --modulos)`; "mantidos no HEAD: tests/mutantes/v049-selar-repositorio-5.json, tests/test_selo_repositorio.py"; "contagem: não prova (passa na base)=38; prova (asserção)=5". Os 5 provam por asserção (B=falha, H=ok); o sexto teste novo (texto a mais no fim) passa na base e só o mutante o prova.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-selar-repositorio-5.json`, rodado por mim: as 7 mutações morreram (`bin/forge-check` linhas 12359, 12360 em três, 12365 em duas e 12378; "morreu" em todas). Conferi a spec contra o diff: a linha `fullmatch`, o molde, a troca por `search` e o `git -C` literal têm cada um um mutante; nenhuma guarda mudada sem mutante.
- Falha reproduzida na cópia: `python3 -m unittest tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` falha com as duas entradas da spec `-4` fora da fonte (as mesmas do log do CI).
- Janela de carga: n/a (mudança de regra, sem velocidade nem E2E).
