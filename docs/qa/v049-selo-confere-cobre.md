---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-confere-cobre
commit: 82060168704bd84ee7575aaac845395a785b45ae
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 selo-confere-cobre (E1.1517)

- ci: 82060168704bd84ee7575aaac845395a785b45ae verde

Revalidação do head 82060168 (a 1.ª rodada parou no 3b2409ab por CI vermelho: fixtures sem Cobre e um `replace` de teste). Delta lido desde e4d79cc5: `bin/forge-check` (`conferir_cobre`), fixtures e testes com o Cobre acrescentado, `test_selo_confere_cobre.py` (+9 testes) e a spec `v049-selo-confere-cobre-2.json` (SCC-M9 a M11).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Furo A1 (ataques 298): brief de código ou volta sem Cobre reprova | `CaemNaBase` (sem Cobre, volta, `cobre_anterior`), `Unidade.test_volta_sem_cobre_reprova` | Tipo codigo/volta | passou |
| Sem Cobre, etapa do papel do destino no Entregar reprova em qualquer Tipo | `test_sem_cobre_e_sem_tipo_reprova`, `..._com_tipo_qa/review/maiusculo_reprova`, `Unidade.test_sem_cobre_com_etapa_do_destino_no_entregar_reprova_em_qualquer_tipo` | Tipo vazio, qa, review, `Codigo` | passou |
| Etapa de outro papel ou fora do pedido no Entregar não exige o Cobre | `Unidade.test_sem_cobre_com_etapa_de_outro_papel...`, `..._fora_do_pedido...nao_reprova_aqui` | E1.2 (outro papel), E1.99 (fora) | passou |
| Volta exige o Cobre pelo Tipo, mesmo sem etapa do destino | `Unidade.test_volta_sem_cobre_de_etapa_de_outro_papel_reprova` | Tipo volta | passou |
| Forma (a) cai na mesma conferência da (b) | `conferir_cobre` única: `cobre not in papeis` cobre forma e etapa (o item `E1` nunca é etapa) | item vs etapa | passou |
| Nenhum teste antigo afrouxado | diff dos testes: só o `Cobre:` acrescentado (fixtures, `brief()`, `setUp`); `cobre=""` explícito nos 2 casos que testam o corte sem Cobre; o `replace` de `test_forge.py` agora tira só a linha do destino | n/a | passou |
| Cada guarda tem mutante | M9 (`or do_destino`), M10 (`== papel_destino`), M11 (`e in papeis`) somam-se aos 8 anteriores | linha de guarda mudada | conferido pela lista (ver abaixo) |

## Cenários e resultado real
- CI do head (`gh pr checks 1397`): bateria (pareceres, passos, python 3.14, verificações longas), instalação, suíte partes 1 a 10, teto de pulados, árvore já provada e catraca (conferência) em `pass`; `catraca (espera rótulo)` pendente, fora do que o brief exige. Suíte não rerrodada.
- À mão, afetados: `python3 -m unittest tests.test_selo_confere_cobre tests.test_etapa_do_brief`: `Ran 121 tests ... OK`.
- Mutantes: `bin/forge-mutante` com as duas specs, `--base e4d79cc5`, não rodou: "o semáforo da máquina saiu 3 ... load1/nproc 1.00 no teto 0.75"; nada executado, sem veredito. Conferi a lista contra o diff: a única linha de guarda nova (`or do_destino`) e o `do_destino` têm M9 a M11; o brief também dispensava mutação. Não conta como rodado.
- Vermelho antes do verde: não rodado nesta revalidação; a base e4d79cc5 não tem o ramo `do_destino`, e M9 é o par vermelho declarado.
