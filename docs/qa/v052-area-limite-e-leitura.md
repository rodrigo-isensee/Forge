---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-area-limite-e-leitura
commit: baf8e189cc80fdd854a0c297f6dd7ceae806408c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-24
---
# QA: v052, E900.97 (PR 1744)

- ci: baf8e189cc80fdd854a0c297f6dd7ceae806408c verde

Volta sobre o parecer de `49544236c`. Delta julgado: `bin/forge-check`, `tests/test_area_git_neutro.py`, as specs de mutação do diff e o fragmento do changelog.

## Achados
- A1 (recomendado) bin/forge-check:7587 · o aviso ainda traz um motivo por vez (atalho, tamanho, credencial): com os três juntos a pessoa tenta salvar quatro vezes. A conta do que fica fora da lista foi resolvida.
- A2 (recomendado) bin/forge-check:7536 · a leitura dupla de cada linha alonga o salvamento de arquivo no limite de tamanho; o delta não muda esse trecho e o tempo não foi medido de novo.
- A3 (recomendado) bin/forge-check:7592 · a recusa desfaz o que a pessoa tinha preparado no git da área; o disco fica intacto. O delta não muda esse ponto.

## Rodada anterior
| Item | Resultado |
|---|---|
| Nome fora do UTF-8 na raiz (review) | fechado |
| Aviso sem dizer que há mais de cinco | fechado |
| Aviso com um motivo por vez | aberto (A1) |
| Tempo no arquivo grande de texto | aberto (A2) |
| Preparado desfeito na recusa | aberto (A3) |
| Três mutantes com queda mais larga que a guarda | fechado |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.89: nome fora do UTF-8 não impede salvar, e o remoto fica igual ao disco | CT-07 e `test_nome_fora_do_utf8_e_salvo_mudado_renomeado_e_apagado` | raiz e `docs/`; novo, mudado, renomeado, apagado | passou |
| E900.89: o aviso conta o que ficou fora da lista | CT-08 e `test_aviso_diz_quantos_ficaram_fora_da_lista` | 1, 5 e 6 itens; o teste cobre 5 e 7 | passou |
| E900.60: tamanho e credencial barrados também com esses nomes | CT-08 | 5 MiB mais 1 byte; credencial falsa; atalho | passou, com A1 |
| E900.60: lista ou tamanho não lido recusa | `test_tamanho_que_o_git_nao_le_recusa`, `test_lista_do_preparado_que_o_git_nao_le_recusa` | objeto ausente | passou |

## Cenários e resultado real
Área, remoto e pasta pessoal descartáveis, com o comando de registro da entrega, pelas fixações de `tests/test_area_git_neutro.py`. A credencial falsa foi montada em pedaços.

- **CT-07.** Nome em latin-1, na raiz e em `docs/`: novo, mudado, renomeado e apagado são salvos nas oito rodadas, com os nomes do remoto iguais, em bytes, aos da pasta.
- **CT-08.** Atalho, arquivo grande e credencial, com 1, 5 e 6 itens, na raiz e em `docs/`, todos com nome em latin-1: recusados, nada enviado, nada preparado. Com 1 e 5 não há conta; com 6, os três avisos terminam a lista em "e mais 1".

Para quem salva no dia a dia, o aviso diz o motivo, até cinco itens, quantos faltam e o que fazer. No nome fora do UTF-8, a letra que não se lê aparece como o sinal de substituição; o resto do nome e a pasta permitem achar o arquivo. Acentuado em UTF-8, renomeado e apagado, sem outro problema, são salvos sem aviso. Acessibilidade e permissões de tela: não se aplicam.

## Testes e mutantes
- `python3 -m unittest tests.test_area_git_neutro`: 27 verdes.
- `bin/forge-mutante --cobertura --base 7d1369bd`: nove condições cobertas, duas isentas, nenhuma descoberta.
- Mutação: não rodada aqui, por ordem do brief. No CI do `commit:`, os cinco jobs das specs do diff estão verdes.
- Cada guarda cai pelo motivo certo: conferido por leitura da troca e do teste apontado. No caso da lista não lida, uma sonda confirmou que a busca de credencial ainda lê o arquivo do disco, e sem a guarda o salvamento seguiria como bem-sucedido: é o comportamento que o teste barra.

Vermelho antes do verde (`bin/forge-testes --vermelho 49544236c --modulos test_area_git_neutro`):

```
vermelho: base=49544236cf30 head=4d59b4d9a2d3 módulos=test_area_git_neutro (restrito por --modulos)
tests.test_area_git_neutro.AreaGitNeutro.test_aviso_diz_quantos_ficaram_fora_da_lista · H=ok · B=falha · prova (asserção)
tests.test_area_git_neutro.AreaGitNeutro.test_nome_fora_do_utf8_e_salvo_mudado_renomeado_e_apagado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=25; prova (asserção)=2
```

## Afrouxamento
**Afrouxamento real: não.** Nenhuma recusa saiu nem ficou mais estreita. O delta devolve o salvamento de um nome que a base aceitava e que a branch tinha passado a recusar, e tipo, tamanho e credencial continuam conferidos para ele (CT-08). A diferença de medida já declarada (o tamanho é o do conteúdo que o git grava) não muda nesta volta.

## CI
No `commit:`, suíte em 10 partes, instalação, verificações longas e mutação verdes; a `catraca` espera o rótulo do dono.
