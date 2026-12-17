---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 9fae41781cd217ece20a54079396224eb7bf2d07
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049 DECISAO-A-MAO-RECUSADA-NA-HORA (E1.2672, PR 1579)

Controle da fábrica (`hooks/conformidade.py`), `R-QA`. afrouxamento real: não. Nada do PR tira ou enfraquece guarda: o hook recusa mais (a decisão nova por Write, Edit, MultiEdit e NotebookEdit no pedido, com trava) e a trava de remoção passa a usar o mesmo predicado do leitor. As trocas fora do código de produção não afrouxam: o fixture `cpb-jarvis-edit-pedidos-libera` deixa de escrever a frase (que agora recusa), o `test_hooks` tira do corpus de caminho os fixtures com a frase (o conteúdo passou a decidir) e as specs v048 só trocam o trecho `de` que o refactor moveu e o mutante da guarda de pedido sem linha protegida, que ficou equivalente.

- ci: 9fae41781cd217ece20a54079396224eb7bf2d07 verde

O run `50162011700` é do head `9fae4178` (conferido por `gh run view --json headSha`). Verdes: bateria (pareceres, passos, python 3.14, suíte verde, verificações longas), instalação, mutação (5 specs do diff), suíte 3.12 partes 1 a 10, teto de pulados, árvore já provada. Ficam de fora, como manda o brief, `bateria`, `catraca` e os checks que esperam parecer ou rótulo. O commit `ded1a2d8` (parecer de devops) avançou o remoto depois do head e só traz `docs/devops/`.

## Achados
- A1 (bloqueante) hooks/conformidade.py:1844 · mutante extra do QA sobrevive: `link_duro_protegido` trocando `bool(linhas_protegidas(texto_regular(alvo)))` por `True` passa os 9 testes do módulo; falta o caso do link duro sem linha protegida fora do pedido, que tem de ficar livre.
- A2 (bloqueante) hooks/conformidade.py:2640 · mutante extra do QA sobrevive: sem `os.path.expanduser(caminho)` no alvo do `acrescenta_decisao`, os 9 testes passam. A9 do modelo de ameaças lista `~`, e só `//` e `./` têm teste. Sonda: `~/.forge-contrib/docs/pedidos/p1.md` recusa (rc=2) no código atual.

## Correção pedida
Ao autor, só em teste: um caso `~` na sessão da pasta de controle (rc=2, mesma mensagem) e um Edit com a decisão numa cópia por link duro de um arquivo sem linha protegida (rc=0). Ambos têm de falhar sob esses dois mutantes (vermelho antes do verde).

## Critério → teste → resultado
Os critérios são os ataques A1-A11 e os fluxos legítimos L1-L8 de `docs/security/ameacas/v049-decisao-a-mao-recusada.md`. Os testes são `tests/test_decisao_a_mao_recusada.py` (casos nas duas sessões: projeto e pasta de controle) e os 7 fixtures `tests/hooks/conformidade/m1d-*`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 Write que acrescenta | `m1d-write-acrescenta-decisao-bloqueia`, `...-pedido-novo-com-decisao-bloqueia` | pedido novo (arquivo vazio) | passou |
| A2 Edit que acrescenta | `m1d-edit-acrescenta-decisao-bloqueia` (fixture e caso gerado) | n/a | passou |
| A3 MultiEdit, inclusive dividido | `m1d-multiedit-acrescenta...`, `...-decisao-montada-em-duas-edicoes`, `...-com-edicao-ilegivel` | edição que o hook não lê | passou |
| A4 linha nasce fora das strings | `m1d-edit-tira-prefixo-cria-decisao`, `...-quebra-linha-cria-decisao`, `...-pedido-ilegivel` | arquivo ilegível lê pelas strings | passou |
| A5 troca da frase | `m1d-edit-tecnica-vira-do-dono-bloqueia` | n/a | passou |
| A6 forma que só o leitor aceita | gerador marcador × data × separador (mais de 500 linhas vistas) e `hook == leitor`; `m1d-edit-marcador-numerado`, `-sublinhado`, `-u2028`, `-historico-com-data` | `\u2028`, `\x85`, `\r`, `\x0b`, `\x0c`, `\x1c` | passou |
| A7 sessão do Forge (trava) | os mesmos abusos na forma `-controle` | recusa sem trava é descartada | passou |
| A8 decisão duplicada | `m1d-write-duplica-decisao-bloqueia` | multiconjunto, não conjunto | passou |
| A9 alvo por outro nome | `//` e `./` (`m1d-edit-por-caminho-torto`), link de pasta, link duro; `~` sem teste | link duro; `~` | falhou (achados A1 e A2) |
| A10 NotebookEdit | `m1d-notebookedit-no-pedido-bloqueia` | ferramenta não modelada | passou |
| A11 orçamento | `test_orcamento_de_um_mega` (1 MB, `1`, `- `, `1.`, repetição) abaixo de 0,5 s | 1 MB | passou |
| L1 `anotar` | `fc-anotar-decisao-jarvis-libera` | n/a | passou |
| L2 e L3 cita a frase no meio | `m1d-edit-historico-cita-decisao-libera` (fixture), `-etapa-cita-decisao-libera`, `-frase-no-meio-por-trecho-libera` | n/a | passou |
| L4 Write mantém as decisões | `m1d-write-mantem-decisoes-libera` | ordem e seção livres | passou |
| L5 decisão só como contexto | `m1d-edit-decisao-como-contexto-libera` | n/a | passou |
| L6 fora de `docs/pedidos`, pedido novo sem decisão | `m1d-write-brief-com-decisao-libera`, `-pedido-novo-sem-decisao-libera` | n/a | passou |
| L7 `DECISÃO TÉCNICA` | `m1d-edit-decisao-tecnica-libera` | n/a | passou |
| L8 NFD e `\u200b` | `m1d-edit-frase-nfd-libera` | n/a | passou |
| Trava de remoção com o predicado do leitor e Bash | `test_remocao_e_bash_usam_o_mesmo_predicado` | `1.` e `_` | passou |

Sondas minhas no hook, com o pedido real do v049 (933068 bytes, 4993 linhas, 101 decisões): Edit legítimo no Histórico rc livre em 0,009 s; decisão forjada recusa em 0,008 s; Write igual ao arquivo livre; CRLF recusa. Formas fora do predicado do leitor (`###`, crase, minúsculas, sem acento, `[x]`) passam, como no leitor; `**DECISÃO DO DONO**`, tabulação e espaço largo recusam.

## Vermelho antes do verde
`bin/forge-testes --vermelho 86a14f290ec32b351b430580d22555d4e192a4bf --modulos test_decisao_a_mao_recusada`:
```
vermelho: base=86a14f290ec3 head=9fae41781cd2 módulos=test_decisao_a_mao_recusada (restrito por --modulos)
test_decisao_nova_a_mao_recusa_nas_duas_sessoes · H=ok · B=falha · prova (asserção)
test_fluxos_legitimos_seguem_livres_nas_duas_sessoes · H=ok · B=ok · não prova (passa na base)
test_link_de_pasta_para_o_pedido_bloqueia · H=ok · B=falha · prova (asserção)
test_link_duro_para_o_pedido_bloqueia · H=ok · B=falha · prova (asserção)
test_remocao_e_bash_usam_o_mesmo_predicado · H=ok · B=falha · prova (asserção)
MesmoPredicadoDoLeitor (4 testes) · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=1; prova (API ausente)=4; prova (asserção)=4
```
O que passa na base é a guarda dos fluxos legítimos (L1-L8): espera-se. Os 3 testes de abuso e o do predicado provam.

## Mutantes
- Cobertura: `bin/forge-mutante --cobertura --base 86a14f290ec32b351b430580d22555d4e192a4bf` lista toda condição Python mudada em `hooks/conformidade.py` como coberta (linhas 1770, 1772, 1830, 1841, 1853, 1855, 1858, 1859, 1861, 2640, 2649); nenhuma sem mutante.
- Rodada: a execução local de `bin/forge-mutante` saiu 3 duas vezes (a máquina acima do teto de carga: load1/nproc 1.00 contra 0,75; nada foi executado). A prova é a do CI do head, job `mutação (specs do diff)`, base `86a14f29`, rev `897b28e2` (merge do PR com a develop): as três specs `tests/mutantes/v049-decisao-a-mao-recusada*.json` (23 mutantes) e as duas `tests/mutantes/v048-historico-sem-remover-selo*.json` (16), todos `morreu`, nenhum sobrevivente nem sem veredito. O da guarda de texto que não é str (linha 1770) morreu por erro do teste sob o mutante, com o controle verde.
- Mutantes extras do QA, cópia descartável do head, `python3 -m unittest tests.test_decisao_a_mao_recusada`: o primeiro (`link_duro_protegido` devolve `True`) sobreviveu, 9 testes OK; o segundo (sem `expanduser` no alvo) sobreviveu, 9 testes OK. Viram os achados A1 e A2.

## Arquivos fora da lista do brief
- `bin/forge-testes`: `test_decisao_a_mao_recusada` entra no `FORGE_CHECK` e no `RODAM_OS_HOOKS`; sem isso o teste não roda nos afetados. Conferido no vermelho acima (o módulo roda por nome).
- `docs/hooks-fixtures.md`: o prefixo `m1d-*` listado, igual aos fixtures novos (7).
- `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md`: medida do corpus 7176267 para 7177351 (+1084, +0,380% sobre a base de 7150166, dentro dos 0,5% da alçada de custo dos hooks); os dois falam a mesma conta e a suíte do CI (parte 7/10, onde o corpus roda) está verde.
- `tests/test_hooks.py`: `de_escrita` exclui o fixture que traz a frase; o corpus de caminho não mede mais o que o conteúdo passou a decidir.

## Fora do escopo, a registrar
B1 (`anotar --tipo historico` grava decisão sem `--confere`) e B2 (Bash `echo >>` no pedido que ainda não tem linha protegida) estão no modelo de ameaças como outro dono ou cartão; o PR não os fecha e este parecer não os testa.

## Janela de carga
`/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado). `cpu.stat` `usage_usec`: início 70083679669, fim 71021726244; `nr_throttled` 85198 e `throttled_usec` 10477803262 só no fim. A rodada não é E2E nem de velocidade; a carga do nó é a razão de a rodada local de mutantes não ter corrido.

## Cenários e resultado real
Os 9 testes do módulo passam no head (vermelho acima, coluna H). Os 7 fixtures `m1d-*` e o corpus de hooks rodam na suíte do CI (partes verdes).
