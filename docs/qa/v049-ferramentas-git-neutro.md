---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ferramentas-git-neutro
commit: b556c12c5479afd05310fe377468e179bb56061d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-25
---
# QA: v049 (E1.3974), ferramentas de teste pelo caminho protegido do git (PR 1737)

Primeiro parecer de QA deste PR. Base de comparação: 9605c02d96336cd492391ff8ed0c0a9037bad930.

- ci: b556c12c5479afd05310fe377468e179bb56061d verde
Run 51820051793 (concluído com sucesso). No topo com os pareceres (d9b9f972), o run 51824203948 também passou, fora a espera deste parecer.

afrouxamento real: não. Comparado com a develop, nenhuma recusa, limite ou teste saiu. A única leitura que passa a ver menos é a mudança não commitada dentro de submódulo: vira aviso em vez de árvore suja, como o PR declara; a cópia que as ferramentas provam é a do commit, que nunca leva esse conteúdo. A troca de commit do submódulo continua contando.

## Achados
- A1 (recomendado) bin/forge-testes:1332 · Reproduzido: o limite estourado ao resolver o sha no `--vermelho` sai como traceback com código 1, que ali quer dizer "nenhum prova"; o esperado é 2, sem veredito. O mesmo `resolver` está sem captura em bin/forge-mutante:2043 (visto na leitura).
- A2 (recomendado) bin/forge_apoio_testes.py:190 · Reproduzido: em clone parcial (blob:none), `forge-mutante --cobertura` dava o relatório na develop e agora sai 2, porque o objeto que falta não é mais buscado. Falha fechada; o PR não declara.
- A3 (recomendado) changelog.d/v049-ferramentas-git-neutro.md:2 · Reproduzido: em cópia com filtro de conteúdo na config, arquivo que o git comum dá como limpo pode aparecer como mudado nas ferramentas. Falha fechada; declarar. O repositório do Forge não usa filtro.

## Cada ferramenta dá o mesmo resultado?
Sonda própria em repositório descartável: as mesmas leituras pelo `bin/` da base e pelo do head, 15 estados, três deles também a partir de uma subpasta (180 leituras de cada lado). As leituras: afetados e fotografia do `forge-testes`, estado da árvore do `forge-testes` e do `forge-mutante`, specs da árvore e do arquivo, mudanças entre commits, arquivo no commit, conserto do `forge_erros` e resolução de ref.

| Estado | Resultado contra a develop |
|---|---|
| Mudança não salva no repositório: editado, preparado, apagado, novo com acento | igual |
| Fim de linha CRLF; `textconv` na config | igual |
| Submódulo com troca de commit: não salva, preparada, no commit do pai, junto de conteúdo sujo | igual; a troca segue à vista |
| Submódulo apagado da pasta | igual |
| Submódulo com arquivo editado ou novo dentro, sem troca de commit | diferente, como declarado: some dos afetados, do estado, da fotografia e das specs, e sai o aviso |
| `diff.ignoreSubmodules=all` na config | diferente, mais estrito: a troca de commit que a config escondia agora aparece |
| Filtro de conteúdo na config | diferente (A3) |

O aviso sai também com o submódulo limpo (pasta não vazia), no stderr, e de uma subpasta mostra o caminho relativo a ela.

A troca de commit do submódulo segue à vista? Sim, em todos os estados acima.

## Critério → teste → resultado
O pedido não tem `CA-n`; os critérios são as perguntas do brief e o que o PR promete.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesmo resultado com mudança não salva | `CopiaComum`, sonda | CRLF, nome com acento, preparado, apagado | passou, com A3 |
| Mesmo resultado com submódulo | `Submodulo`, sonda | sujo, novo, apagado, pasta vazia, subpasta | passou; a diferença é a declarada |
| Troca de commit do submódulo à vista | `test_troca_de_commit_continua_a_vista`, sonda | config que a esconde | passou |
| Nunca recua para o git sem proteção | `Falhas`; sonda sem o `forge-check` ao lado | ausente, link, limite | passou: nenhum comando saiu 0 |
| Leitura que falha para a ferramenta | sonda com `rev-parse`, `status` e `diff` falhando | código de saída | mesmos códigos da develop; o caso do limite é o A1 |
| Busca da base traz só a base | `BuscaDaBase` | submódulo, sem rede | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 9605c02d96336cd492391ff8ed0c0a9037bad930 --modulos test_ferramentas_git_neutro`:

```
vermelho: base=9605c02d9633 head=d9b9f972fa03 módulos=test_ferramentas_git_neutro (restrito por --modulos)
contagem: não prova (passa na base)=5; prova (API ausente)=4; prova (asserção)=11
```

Voltaram à base os cinco arquivos de `bin/`, o fragmento e os dois pareceres; nenhum teste cai no head. Os cinco que passam na base guardam o que não podia mudar.

## Testes e mutação
Módulos que o diff toca, um por vez, com a máquina carregada:

18 módulos, 845 testes, todos verdes, 1 pulado (em `test_testes_tocados`): `test_ferramentas_git_neutro`, `test_mapa_calculado`, `test_forge_testes`, `test_forge_testes_corte_barato`, `test_forge_erros`, `test_forge_pronto`, `test_testes_tocados`, `test_forge_mutante`, `test_forge_mutante_teto`, `test_mutante_vez_na_pasta`, `test_afetados_catraca_custo`, `test_esperar_a_vez_unica`, `test_pre_push_afetados`, `test_pre_push_leve`, `test_pre_push_parecer_curto`, `test_pre_push_semaforo`, `test_semaforo_carga` e `test_semaforo_rodada`.

Mutação: não repetida aqui; as onze listas do diff passaram no CI. O `--cobertura` não foi rodado por mim.
