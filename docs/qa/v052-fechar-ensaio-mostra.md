---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-ensaio-mostra
commit: 39df36a96c5c8f5d7aa7c2fedf41f170645c98da
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-31
---
# QA: v052, o ensaio do fechamento mostra o que faria (PR 2066)

Aprovado em `39df36a96c5c`, com dois achados recomendados de severidade baixa, que viram cartão.

afrouxamento real: não. Na rodada real a prova do merge é a mesma, só mudou para uma função, e o argumento novo do `forge-copia` vai vazio. No ensaio nada passou a apagar.

- ci: 39df36a96c5c8f5d7aa7c2fedf41f170645c98da verde

## Achados
- A1 (recomendado) bin/forge-fechar:2830 · ensaio do --limpar sem cópia em wt nem worktree da branch não lê a prova nem lista as branches local e remota; com PR MERGED a rodada real as apaga, e a linha `cópias: nenhuma` não diz isso. Lido no código, não executado.
- A2 (recomendado) bin/forge-fechar:2925 · o passo 7 manda ver a faxina geral com `--limpar --dry-run` depois do merge, mas sem `--sem-limpar` o fechamento já a rodou ali; antes do merge o ensaio da limpeza para sem prova, e o alcance não se vê por essa branch. Lido no código.

## Critério → teste → resultado
Testes de `tests/test_fechar_ensaio_mostra.py`, salvo indicação.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O ensaio não apaga nem grava | `LimparMostra.ensaio` (foto antes e depois) e `CartaoDoCorpo.ensaio` | cópias, repositório fora os objetos, refs, worktrees, servidor, quadro | passou |
| O listado é o que a rodada real apaga | os casos com `confere_com_a_real` | clone, solta, link, `.lixo` que é link, worktree limpa e suja, outra branch, outro origin, recente | passou; ressalva A1 |
| Cartões do corpo do PR | `test_o_ensaio_anuncia_os_cartoes_do_corpo_que_a_rodada_real_move` e os 4 vizinhos | sem PR, fork, sem quadro, leitura que falha | passou |
| Sem prova de merge, para como a real | `test_sem_prova_do_merge_o_ensaio_para_como_a_rodada_real`, `test_pr_fechado_sem_merge_lista_pelo_forge_copia` | PR aberto, nenhum PR, leitura que falha, PR fechado | passou |
| Aviso da faxina geral | `test_lista_as_copias_e_avisa_da_faxina_em_outras_branches`, `test_faxina_que_nao_alcanca_outra_branch_diz` | alcança ou não outra branch | passou; ressalva A2 |
| Módulo novo na lista fixa | `tests/test_testes_tocados.py` (256 testes, 1 pulado) | mapa de testes | passou |

Permissões e acessibilidade: n/a (linha de comando).

## Limites declarados pelo autor
1. Sem cópia para julgar, o ensaio sai com 0 sem prova de merge: aceitável, porque diz que não conferiu a prova e não apaga. A omissão das branches nesse caso é o A1.
2. A busca de commits acrescenta objetos ao repositório sem criar ref: aceitável num ensaio. Não muda ref, índice, árvore de trabalho nem servidor, e o cabeçalho do script declara. Objeto sem ref fica sujeito à coleta do git.

Com pendência, o ensaio sai com 0 e diz na linha `ensaio, como a rodada real terminaria:` o que ficaria; o cabeçalho declara.

Há uma observação sobre comportamento anterior a este PR, levada fora deste parecer.

## CI
Lido em 31/12, perto das 21:35 (-03), no head `39df36a96c5c`: concluídos e verdes `bateria (python 3.14)`, `bateria (suíte verde, falta parecer)`, `bateria (passos)`, `bateria (verificações longas)`, `catraca` e os 7 jobs de `mutação (specs do diff)`; pendente só `bateria (espera parecer)`. Os mutantes que dependiam do CI: EM-M10 morreu também na rodada local; P2, M23 e M7 valem pela conclusão verde do job da spec (o log do CI não foi lido).

## Vermelho antes do verde
`bin/forge-testes --vermelho e7d32572851e56fab975df0e59b2355de2c3fe71 --modulos test_fechar_ensaio_mostra`, rc 0:

```
vermelho: base=e7d32572851e head=39df36a96c5c módulos=test_fechar_ensaio_mostra (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-ensaio-mostra.md
contagem: não prova (passa na base)=1; prova (asserção)=13
```

O que não prova é `CartaoDoCorpo.test_pr_de_fork_nao_conta`: a base não anunciava cartão nenhum do corpo. O mutante EM-M37 guarda o filtro de fork e morreu.

## Mutantes
`bin/forge-mutante --cobertura --base e7d32572851e56fab975df0e59b2355de2c3fe71`: rc 0, linhas de guarda mudadas listadas como cobertas.

`bin/forge-mutante --processos 2` com as 4 specs `tests/mutantes/v052-fechar-ensaio-mostra*.json`, `rev=39df36a96c5c`: rc 0, EM-M1 a EM-M53 `morreu` (53 de 53). O semáforo da máquina estava indisponível no sandbox e a ferramenta seguiu com folga de CPU. As 3 specs antigas com trecho atualizado valem pelo CI do head.

## Não verificado
- O cenário do A1 não foi executado: não há teste do projeto que o monte.
- A suíte inteira não rodou aqui (vale o CI do head).
