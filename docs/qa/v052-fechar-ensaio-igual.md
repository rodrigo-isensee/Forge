---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-ensaio-igual
commit: 6cc00526af997ba28486ebdb55431da21e70c4b7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, ensaio do fechamento igual à rodada real (PR 1991, E900.986)

- ci: 6cc00526af997ba28486ebdb55431da21e70c4b7 verde
  (`gh pr checks 1991`; pendente só `bateria (espera parecer)`.)

Veredito: nos casos entregues, o ensaio para onde a rodada real para e a correção pedida na mensagem resolve. Sem achado sobre o que mudou.

afrouxamento real: não. O que mudou só recusa mais ou muda o texto da busca sugerida: nenhum fechamento que parava na develop passou a seguir nas sondas, e nada saiu das specs de mutantes antigas (duas só acompanham as linhas movidas).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Faixas só ASCII (I2312-0573) | `FaixaAscii` e sonda C1 | letra, dígito e largura fora do ASCII, três formas de definir a localidade | passou |
| `--ref` e item de lote com `refs/` | `RefComRefs` e sonda C2 | `refs/heads/` e `refs/remotes/origin/`, com e sem `--limpar` | passou |
| `index.lock` na worktree da branch | `IndexLock` e sonda C3 | worktree, cópia principal na branch, `--sem-limpar` | passou |
| Versão da marca no P1 | `PromoverP1` e sonda C4 | ausente, `-rc`, prefixo `v`, dois e quatro números | passou |
| Busca pedida sem refspec padrão | `BuscaSemRefspec` e sonda C5 | sem refspec, só a develop, padrão, sem `+`, nome com `;` e `$` | passou |
| Fechamento comum | sonda C7 | ensaio e rodada real | passou, igual nos dois lados |
| Ensaio não grava | foto de todo arquivo do clone e do remoto | ref, índice, arquivo | passou, com a ressalva abaixo |

## Plano
Caminho feliz (C7), bordas e erros (C1 a C5), mais a base andada no servidor (C6). Permissões: o rótulo do dono não mudou no diff. Acessibilidade: não se aplica (linha de comando).

## Cenários e resultado real
Repositório, remoto e `gh` descartáveis; develop em `d3521e273d60` e head em `6cc00526af99`, mesma sonda.

| Caso | Develop: ensaio / real | Head: ensaio / real |
|---|---|---|
| Valor fora do ASCII em `--cartao`, com localidade UTF-8 | passa da forma e para depois | 1 pela forma, nas cinco amostras |
| `--ref refs/...` | 1 pedindo busca que não serve / 1 | 1 / 1, mesma frase, com o nome certo |
| Item de lote com `refs/` | 0 / 1 | 1 / 1, mesma frase |
| `index.lock` na worktree da branch | 0 / 1 | 1 / 1, mesma frase; o `rm` pedido resolve e o ensaio não apaga o lock |
| Marca sem versão X.Y.Z (cinco formas) | 0 / 1 | 1 / 1, mesma frase |
| Clone sem refspec padrão, obedecendo a mensagem | repete a mesma parada | duas buscas, ensaio 0 e rodada real 0 |
| Fechamento comum | 0 / 0 | 0 / 0; saída e chamadas iguais, fora log e shas |

- O ensaio grava o log da rodada, nos dois lados. Com a base andada e a `origin/develop` atual, os dois lados gravam também objetos soltos no `.git/objects` (o `merge-tree` do 1c); nenhuma ref, índice ou arquivo de trabalho muda. Não é do diff.
- `python3 -m unittest -q tests.test_fechar_ensaio_igual`: 13 testes, OK.
- Simulação de merge com a develop em `d3521e273d60`: sem conflito; ela não mudou `bin/forge-fechar` nem `tests/test_fechar.py`.

## Diferenças que já estavam na develop
Iguais na develop e no head, fora do diff; as duas primeiras o corpo do PR declara. Não são achados desta entrega.
- Ensaio da promoção com marca que não está na develop do servidor: ensaio 0, rodada real para no P1.
- Base andada no servidor com a `origin/develop` local velha: ensaio 0, rodada real para no 2b. Em clone sem o refspec padrão, a busca curta que o 2b pede não atualiza a ref e a parada se repete.

## Vermelho antes do verde
```
vermelho: base=2f3d3289cb98 head=6cc00526af99 módulos=test_fechar_ensaio_igual (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-ensaio-igual.md
contagem: não prova (passa na base)=3; prova (asserção)=10
```
Os três que passam na base são controles do que não podia mudar (versão boa, worktree sem lock, recusa sem localidade).

## Mutação
`bin/forge-mutante --cobertura --base 2f3d3289cb98e86fbebd967fcffc38f9522e83d3`: saída 0; as linhas de guarda mudadas em `bin/forge-fechar` estão cobertas, e o que sobra é texto de mensagem. A rodada dos mutantes é a do CI no mesmo sha (a máquina estava carregada): `mutação (specs do diff)` verde em `v052-fechar-ensaio-igual.json`, `v048-fechar-rele-pr-resto.json` e `v049-fechar-dryrun-copia-da-branch.json`.
