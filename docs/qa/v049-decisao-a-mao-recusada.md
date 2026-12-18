---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: c35e4d7867b3303f0e399bc3446fb478d4a3c49b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 DECISAO-A-MAO-RECUSADA-NA-HORA (E1.2769, revalidação do PR 1579, volta E1.2757)

Controle da fábrica (`hooks/conformidade.py`), `R-QA`. afrouxamento real: não. O delta `e761c13a..c35e4d78` só acrescenta guarda: a união das decisões ganha a linha que o `forge_dono` conta (S1), o Edit reaplicado com aspas retas recusa se o pedido cita a frase (S2), o pedido por link simbólico ou duro é alcançado (S3/S4) e `bin/forge_dono.py` entra no mapa do `bin/forge-testes`. Nenhuma guarda sai nem enfraquece.

- ci: c35e4d7867b3303f0e399bc3446fb478d4a3c49b verde

O run `50283697951` é do head (`gh run view --json headSha` = `c35e4d78`). Verdes: bateria (pareceres, passos, python 3.14, suíte verde, verificações longas), instalação, mutação (lista das specs e as 7 specs do diff, `-5` e `-6` inclusas), suíte 3.12 partes 1 a 10, teto de pulados, árvore já provada, catraca (conferência e conferência verde). Ficam fora, pelo brief: `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, e o check `catraca` (run `50283697903`, 4 s) vermelho, que espera o rótulo; não li o log dele.

## O que mudou
`forge-check parecer delta` sobre `e761c13a..c35e4d78` lista no meu domínio: `hooks/conformidade.py`, `bin/forge-testes`, `tests/test_decisao_a_mao_recusada.py`, `tests/test_testes_tocados.py`, `tests/apoio_volta_unica.py`, `tests/provas/v0479-corpus-custo.md`, o fragmento do changelog e as specs `-2` a `-6` e a base. Depois do head, o remoto só ganhou pareceres de devops e review (`398db5a2`, `1734a3af`); nada de código.

## Delta → teste → resultado
| Item | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1: carimbo que só o `forge_dono` lê (segundos, fuso, `~`, `h`) | `test_gerador_s1_o_que_o_forge_dono_conta_o_hook_recusa`; mutantes DM-M32 a M36 | linha que o leitor não conta mas o `forge_dono` sim | passou; mutantes mortos |
| S1: `forge_dono` não carrega, falha fechada | `test_forge_dono_que_nao_carrega_vale_none`, `test_sem_o_forge_dono_toda_linha_com_a_frase_conta` (DM-M33, M43) | `registro_do_dono()` None: toda linha com a frase conta | passou; vermelho na base (API ausente) |
| S2: Edit com aspas retas sobre frase com curvas | `test_decisao_nova_a_mao_recusa_nas_duas_sessoes`, `test_write_sem_texto_nao_passa_pelas_aspas` (DM-M37 a M39) | aspas curvas e retas; `old_string` que não casa nem assim, com a frase no pedido | passou |
| S3/S4: pedido por link simbólico ou duro | `test_pedido_por_outro_nome_bloqueia` (DM-M40 a M44) | `os.path.samestat`; escrita sem a frase fora do pedido segue livre | passou; vermelho na base (asserção) |
| Regra de `bin/forge_dono.py` no mapa | `tests/test_testes_tocados.py` | arquivo tocado roda os hooks, `test_forge_dono`, `test_forge`, `test_oraculo_v047` | passou |
| `MEDIDA_DO_CORPUS` 7177351 → 7180061 | `tests/provas/v0479-corpus-custo.md`, `tests/apoio_volta_unica.py` | +2710 (+0,418% sobre 7150166), abaixo da alçada de +0,5% | conta conferida (7177351+2710=7180061; 29895/7150166=0,418%); a medida em si é conferida pelo CI (3.12), verde |

Sonda direta em `linhas_de_decisao` (coerente com o `LINHA_DO_REGISTRO` do `forge_dono`, que exige `:` depois da data): `- 2026-12-01 10:00: DECISÃO DO DONO: x` conta; `2026-12-01 10:00:33-03:00: DECISÃO DO DONO: x` conta; `ORDEM DO DONO` e a frase no meio do texto não contam. O brief cita um "caso livre que passou do p1 ao p2" que não consegui identificar com esse nome no delta; os casos livres que sondei seguem livres.

## Vermelho antes do verde
`bin/forge-testes --vermelho e761c13a9797d389c2830d344f3279a8bed29968 --modulos test_decisao_a_mao_recusada`:
```
vermelho: base=e761c13a9797 head=c35e4d7867b3 módulos=test_decisao_a_mao_recusada (restrito por --modulos)
test_pedido_por_outro_nome_bloqueia · H=ok · B=falha · prova (asserção)
test_gerador_s1_o_que_o_forge_dono_conta_o_hook_recusa · H=ok · B=falha · prova (asserção)
test_forge_dono_que_nao_carrega_vale_none · H=ok · B=erro · prova (API ausente)
test_sem_o_forge_dono_toda_linha_com_a_frase_conta · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=11; prova (asserção)=3; prova (API ausente)=2
```
Os 11 que passam na base são regressões de guarda que já existia (link duro, `~`, M1 com trava etc., provadas pelos mutantes do parecer anterior), não regra nova.

## Mutantes
- Cobertura: `bin/forge-mutante --cobertura --base e761c13a9797d389c2830d344f3279a8bed29968`: toda condição mudada (`conformidade.py` 1779 a 1916 e 2700) sai "coberta" por mutante declarado; nenhuma sem mutante. As linhas "spec editada" só dizem que specs antigas mudaram.
- `bin/forge-mutante --base e761c13a9797d389c2830d344f3279a8bed29968 tests/mutantes/v049-decisao-a-mao-recusada-5.json tests/mutantes/v049-decisao-a-mao-recusada-6.json`: `base=e761c13a9797 mb=e761c13a9797 rev=c35e4d7867b3`, DM-M32 a DM-M44 (13), todos `morreu` (M33 e M43 por erro do teste sob o mutante, com o controle verde). Sobrevivente: nenhum.

## Testes
`python3 -m unittest tests.test_decisao_a_mao_recusada tests.test_testes_tocados`: 262 testes, OK (1 pulado, já existente; não conta como aprovado de nada). A suíte inteira é a do CI no mesmo sha.

## Janela de carga
Sem `cpu.pressure` consultado; a primeira tentativa de mutantes foi recusada pelo teto (load1/nproc 1,00), a segunda rodou com load 0,00 e 12,5 GB livres. Rodada curta, não é E2E.
