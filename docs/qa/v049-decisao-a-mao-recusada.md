---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: fd516a36fdfd813906bc9773d368b90247da080d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 DECISAO-A-MAO-RECUSADA-NA-HORA (E1.2793, revalidação do PR 1579, volta E1.2780)

Controle da fábrica (`hooks/conformidade.py`), `R-QA`. afrouxamento real: não. O delta `c35e4d78..fd516a36` só amplia a guarda: `pedido_por_outro_nome` passa a valer em toda escrita (não só na que traz a frase), alcança o destino pendente por link simbólico, a pasta `docs/pedidos` que é link e o link duro sem linha protegida. Nenhuma guarda sai nem enfraquece; o arquivo de fora sem pedido que o alcance segue livre.

- ci: fd516a36fdfd813906bc9773d368b90247da080d verde

Run `50298513671` (CI), `50298513676` (Catraca) e `50298513670` (Obsoletas) do `fd516a36`, todos `success`. O descendente `31623492` (diff só em docs/reviews e docs/security) também tem CI `50302770864` verde, com as specs `-6` e `-7` e a suíte 3.12 partes 1 a 10. Ficam fora, pelo brief, `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes.

## O que mudou
`forge-check parecer delta` (base `c35e4d78`) lista no meu domínio: `hooks/conformidade.py`, `tests/test_decisao_a_mao_recusada.py`, specs `-6` (editada) e `-7` (nova), o fragmento do changelog. Depois do `fd516a36` o remoto só ganhou pareceres de segurança e review.

## Delta → teste → resultado
| Item | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do review: conferência do pedido por outro nome em toda escrita (S1 a S3) | `test_pedido_por_outro_nome_sem_a_frase_na_escrita_bloqueia`; DM-M40, M41 | escrita sem a frase fora do pedido; duro sem pedido segue livre | passou; vermelho na base; mutantes mortos |
| A1/A2 da segurança: destino pendente por link simbólico (X1, X1b), duro que completa a frase (X2) | mesmo teste; DM-M42, M48, M49, M50 | arquivo que ainda não existe (`os.stat` falha); `st_nlink`; `samestat` | passou; mortos |
| Pasta `docs/pedidos` que é link; `.txt` e simbólico sem `.md` livres | mesmo teste (subcasos); DM-M45, M46 | só `.md`; `dirname` igual ao realpath da pasta | passou; mortos |
| Write em `sub/docs/pedidos/p3.md` (outra pasta) | `ABUSOS["m1d-write-pedido-de-outra-pasta-bloqueia"]`; duro de pedido fora das raízes em `test_link_duro_...` | pelo caminho só | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho c35e4d7867b3303f0e399bc3446fb478d4a3c49b --modulos test_decisao_a_mao_recusada` (rc=0):
```
vermelho: base=c35e4d7867b3 head=3162349257f3 módulos=test_decisao_a_mao_recusada (restrito por --modulos)
tests.test_decisao_a_mao_recusada.DecisaoAMaoRecusada.test_pedido_por_outro_nome_sem_a_frase_na_escrita_bloqueia · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=16; prova (asserção)=1
```
Os 16 que passam na base são regressões de guarda anterior, não regra nova do delta. (O head do vermelho é o descendente só de docs; o código é o do `fd516a36`.)

## Mutantes
- Cobertura: `bin/forge-mutante --cobertura --base c35e4d78`: `conformidade.py:1893`, `1899` e `1909` cobertos por declarados (M40, M41, M45, M46, M49, M50); `1896` isenta com justificativa que confere (a pasta por link, M45/M46, já recusa). Linha de guarda mudada sem mutante: nenhuma. Aviso: "isenta velha" para `meu.st_nlink > 1` na spec `-7` (a linha já é coberta por M49/M50); só limpeza da spec, não bloqueia.
- `bin/forge-mutante --base c35e4d7867b3303f0e399bc3446fb478d4a3c49b tests/mutantes/v049-decisao-a-mao-recusada-6.json tests/mutantes/v049-decisao-a-mao-recusada-7.json`: `base=c35e4d7867b3 mb=c35e4d7867b3 rev=3162349257f3`, DM-M40 a M46, M48 a M50 (10, o M47 não existe na spec), todos `morreu` (M43 por erro do teste sob o mutante, com o controle verde). Sobrevivente: nenhum; rc=0.

## Testes
`python3 -m unittest tests.test_decisao_a_mao_recusada`: 17 testes, OK. A suíte inteira é a do CI no mesmo sha.

## Janela de carga
Início: `/proc/loadavg` 4.49 (nó inteiro, não vale); a 1ª tentativa dos mutantes foi recusada pelo teto, a 2ª rodou com load1/nproc 0.00 e 14,4 GB livres. `cpu.pressure` indisponível no sandbox. Rodada curta, não é E2E.
