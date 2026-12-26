---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 676dc7ceaf4ffc8f91a21040f44ade49260b9919
parecer: reprovado
escopo: completo
bugs_criticos: 1
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4017)

Reprovado por uma perda reproduzida (A1). No resto, o PR faz no brinquedo o que promete.

- ci: 676dc7ceaf4ffc8f91a21040f44ade49260b9919 verde

Fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam os pareceres.

## Achados
- A1 (bloqueante) bin/forge-copia:1201 · Pasta ilegível em .forge/run ao lado dos seis registros: o status sai com rc 0 e a cópia passa a sair; o --apagar a move ao .lixo e falha, e a rodada seguinte, com a permissão de volta, apaga o arquivo. A base segurava. Reproduzido.
- A2 (recomendado) bin/forge-copia:1208 · Quem fica por arquivo novo ou ignorado recebe só a categoria "mudança ou arquivo novo (ou ignorado)", sem o nome do arquivo: não dá para saber se é autoria.jsonl, doutor ou trabalho. Já era assim na base.

## Defeito A1
- Severidade: crítica pela escala do QA (perda de dados). A condição é rara: exige subpasta que o dono da limpeza não lê. A segurança classificou como média. Responsável: autor do corte 1.
- Passos: cópia de item terminado com os seis registros; `.forge/run/sub/trabalho.txt`; `sub` com modo 000; `varrer --seco`; `varrer --apagar`; `sub` volta a 755; `varrer --apagar`.
- Esperado: a cópia fica, como na base.
- Obtido na base: `fica`, nas três rodadas, e o arquivo sobrevive.
- Obtido na branch:
```
sairia 'u-branch': o item de 'melhoria/x' acabou; limpa e com tudo na origem
fica 'u-branch': não consegui apagar ([Errno 13] Permission denied: 'u-branch-1798311947/.forge/run/sub')
terminei .lixo/'u-branch-1798311947': sobra de uma varredura interrompida
branch trabalho.txt sobrevive: só o da cópia da base
```
- Correção e teste: segurar quando o `git status` avisar que não abriu uma pasta. O teste precisa rodar sem o privilégio de ignorar permissão: como root ele não reproduz (aqui usei `setpriv --bounding-set=-dac_override,-dac_read_search`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| T1 os seis registros saem | 2 testes `test_t1_*` e conjunto de brinquedo | os seis nomes | passou |
| T2 e T3 outro nome ou pasta segura | `test_t2_t3_*`, `test_t3_*`, sondas | nome exato, subpasta, quebra de linha | passou |
| T3 subpasta segura | sonda com a subpasta ilegível | permissão | falhou (A1) |
| T4 registro não ignorado segura | `test_t4_*` | `??` | passou |
| T5 mudança, commit não enviado, stash, `.env` | `test_t5_*` e sondas | trabalho ao lado dos seis | passou |
| T6 atalho no lugar da pasta | `test_t6_*` | alvo de fora intacto | passou |
| Parecer em `.forge/pareceres` segura | sonda | corte 2 fora deste PR | passou |
| Arquivo desconhecido em `.forge/run` segura | sondas | arquivo solto e subpasta legível | passou |

## Medida no brinquedo (`varrer --seco`, base fdbe6ab3 e head 676dc7ce)
Conjunto de 12: 2 limpas, 5 só com os seis registros, 3 também com parecer, 1 também com `autoria.jsonl`, 1 com mudança.

- base: `2 sairiam e 10 ficam`; branch: `7 sairiam e 5 ficam`. Confere com o corpo do PR. As 5 novas são as que só têm os seis registros.

## A mensagem de quem fica diz o motivo?
| Quem fica | Base | Branch |
|---|---|---|
| mudança, `.env`, parecer, arquivo desconhecido | mudança ou arquivo novo (ou ignorado) | igual, sem o nome do arquivo (A2) |
| commit não enviado, com os registros | mudança ou arquivo novo (ou ignorado) | commit fora da origem |
| stash, com os registros | mudança ou arquivo novo (ou ignorado) | tem stash |
| escrita há menos de 60 min | uso recente | uso recente |

## Sondas sobre cópias de brinquedo (`varrer --apagar` e `limpar` da branch)
- Seguraram: mudança; commit não enviado; stash; parecer; `.forge/run/qualquer.bin`; `.forge/run/meu-slug/run.json`; `.forge/run/doutor`; `.forge/run/erros.log.1`; registro posto no índice.
- Saiu como previsto: cópia sem regra de ignorar na raiz, só com o `.gitignore` de `.forge/run/` que ignora tudo.
- Atalho simbólico no lugar de `testes.log`: o `limpar` solta a cópia e o alvo de fora fica intacto (ataque A2 do modelo de ameaças, aceito no corte 1).

## Vermelho antes do verde (rodado pelo QA)
```
vermelho: base=fdbe6ab3d987 head=676dc7ceaf4f módulos=test_forge_copia_gerados (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-solta-run.md
test_t1_o_varrer_apagar_tira_a_copia_e_poupa_a_de_uso_recente · H=ok · B=falha · prova (asserção)
test_t1_so_com_os_seis_registros_a_copia_sai · H=ok · B=falha · prova (asserção)
test_t5_trabalho_ao_lado_dos_registros_segura · H=ok · B=falha · prova (asserção)
test_t2_t3, test_t3, test_t4, test_t6 · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=4; prova (asserção)=3
```
Os quatro que passam na base guardam o que já segurava; a mutação é a prova deles.

## Testes e mutação
- Local, só o que o diff toca: `tests.test_forge_copia_gerados` e `tests.test_testes_tocados`, `Ran 262 tests`, `OK (skipped=1)`.
- Mutação no job `mutação (specs do diff)` do CI do head, `base=fdbe6ab3d9871bf83f3e498c3e7ba7e771e1e1bf`: os 8 mutantes de `tests/mutantes/v049-copia-solta-run.json` saíram `morreu` (7 em `bin/forge-copia:1176`, 1 em `bin/forge-copia:1168`).
- `forge-mutante --cobertura`: a condição mudada (`bin/forge-copia:1176`) está coberta.

## Não verificado
- `varrer --enviadas`: recusou na base e na branch porque o `gh` falso do brinquedo não o atende. `--entregues` não rodou. Os dois passam pela mesma `sujeira()`.
- Nenhuma cópia real foi limpa nem medida.
