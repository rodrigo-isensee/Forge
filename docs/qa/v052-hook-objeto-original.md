---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-objeto-original
commit: 3e9e9c17e0d307363e3b2530ffdf9cccee14ee59
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, o hook `conformidade` lê a lista fechada no objeto original (PR 2112, E900.1899)

Aprovado. Numa cópia comum a resposta à gravação de parecer não mudou. A resposta só muda quando a leitura local do git difere do objeto original. Afrouxamento real: não.

- ci: 3e9e9c17e0d307363e3b2530ffdf9cccee14ee59 verde

## Achados
- A1 (recomendado) tests/test_hook_objeto_original.py:45 · o teste do enxerto passa também sem o conserto: a leitura alterada não depende dos pais do commit, então ele não prova a correção. Remover, ou dizer no texto que só guarda o comportamento atual.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista presente no original e oculta na leitura local: recusa | `test_objeto_trocado_nao_esconde_a_lista` e sonda base x head | commit e árvore | passou; cai sem o conserto |
| Lista ausente no original e mostrada na leitura local: dorme | `test_objeto_trocado_nao_inventa_a_lista` e sonda base x head | commit | passou; cai sem o conserto |
| Enxerto de pais não muda a resposta | `test_enxerto_nao_esconde_a_lista` | n/a | passou; passa também sem o conserto (A1) |
| Cópia comum: mesma resposta de antes | sonda base x head e classes `ParecerDeItem` e `ParecerDeItemNoForge` | sem lista, sem ref, raso, parcial | passou |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 73da3e8b14faaad6b76ac9030323d7b46aada04c --modulos test_hook_objeto_original` (rodado como root).

```
vermelho: base=73da3e8b14fa head=3e9e9c17e0d3 módulos=test_hook_objeto_original (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-objeto-original.md, hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v052-hook-objeto-original.json, tests/test_hook_objeto_original.py
tests.test_hook_objeto_original.ObjetoOriginal.test_enxerto_nao_esconde_a_lista · H=ok · B=ok · não prova (passa na base)
tests.test_hook_objeto_original.ObjetoOriginal.test_objeto_trocado_nao_esconde_a_lista · H=ok · B=falha · prova (asserção)
tests.test_hook_objeto_original.ObjetoOriginal.test_objeto_trocado_nao_inventa_a_lista · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=2
```

## Cópia comum: antes e depois
Sonda em repositórios de mentira, com a árvore da base e a do head. Foram 13 cenários e 8 destinos de gravação pela ferramenta de escrita em cada um (os quatro pareceres de item, o modelo, um relatório de bug, o parecer a publicar e um documento comum).

- Iguais na base e no head: sem a lista; lista só na `develop`, só no `HEAD` ou nas duas; worktree; clone raso; clone parcial; repositório reempacotado; sem a ref da `develop`; troca de objeto sem relação com a lista; enxerto.
- Diferentes, só nos quatro pareceres de item: lista oculta na leitura local passa de aceite para recusa; lista que só a leitura local mostra passa de recusa para aceite.
- Gravação por comando de shell: fora da sonda; vale o que as 26 provas das duas classes já existentes cobrem, verdes no head.

## O caso em que a resposta muda para aceite
Afrouxamento real: não. Não bloqueia.

- A regra é: a recusa vale depois que a lista chegou à `develop` do `origin` ou ao `HEAD`. No caso julgado, nenhum dos dois originais a tem.
- A resposta nova é a mesma que uma cópia comum dos mesmos commits já dava antes do conserto (cenário sem a lista).
- A recusa que some vinha de um conteúdo que existe só na cópia e que o remoto não tem. Ela não protegia estado algum do repositório.
- Não se abre caminho novo para liberar a gravação: com o conserto, a leitura local deixa de poder ocultar a lista, que era o sentido que liberava.

## Mutante e custo, pelo CI do head
- Job `mutação (specs do diff)`: `tests/mutantes/v052-hook-objeto-original.json`, o mutante da guarda em `hooks/conformidade.py:376` (retirar a leitura do objeto original) morreu.
- `bin/forge-mutante --cobertura --base 73da3e8b14faaad6b76ac9030323d7b46aada04c`: rc=0, nenhuma condição sem mutante. Há uma linha de guarda mudada e um mutante para ela.
- Custo: os módulos de teste de custo e de corpus do hook rodaram nas partes da suíte, todas verdes. O registro do CI não publica número para a leitura alterada. O número no corpo do PR é medição do autor, não conferida aqui. Pelo diff, as chamadas ao git são as mesmas; só o ambiente delas muda.

## Não coberto
- Suíte completa e mutação não rodaram nesta máquina; valem as do CI.
- Acessibilidade e E2E: não se aplicam (sem tela).
