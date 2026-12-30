---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ci-local-rede-neutra
commit: 3f50e04f856647c4de7fedc2676f2d933966bab6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052 E900.1060 (PR 1998, conferência local lê a rede do usuário)

A conferência local passa a ler a rede sem obedecer à configuração da cópia conferida. O caminho comum sai igual ao da base. Um achado baixo, recomendado.

afrouxamento real: não. A mudança só acrescenta recusas e restringe o que a configuração da cópia consegue fazer; nenhuma conferência dos testes que já existiam saiu (só os dublês acompanham a leitura nova) e o check `catraca` está verde.

Linha de prova do CI. O único pendente é o que espera o parecer.

- ci: 3f50e04f856647c4de7fedc2676f2d933966bab6 verde

## Achados

- A1 (recomendado) scripts/ci-local:639 · o nome da branch base entra sem codificação no endereço do `gh api`; com `#` no nome, o GitHub responde por outra referência (medido só em leitura). As bases do fluxo não usam esse caractere.

## Critério → teste → resultado
Sem especificação de UX: os critérios são os da etapa. Comparação feita com o script da base e o do head, em repositório, casa, remoto e `gh` descartáveis.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Endereço e reescrita definidos na cópia não decidem a busca | CT-1, módulo novo | escopo local, worktree e arquivos incluídos | passou |
| Tag e branch de mesmo nome não trocam a base | CT-2, módulo novo | nome curto, nome com forma de sha | passou |
| Filtro e programa declarados na cópia não rodam | CT-3, módulo novo | rede, ganchos, filtro | passou |
| Cópia comum, PR de outra pessoa e base que andou saem iguais | CT-4 | caminho honesto | passou |
| Cada parada diz o motivo e não deixa sobra | CT-5 | falha do `gh`, da busca e da worktree; interrupção | passou |

## Cenários e resultado real

CT-4, saída e código iguais na base e no head: PR comum com e sem `--publicar`; PR de outra pessoa do mesmo repositório; PR de fork sem e com `--confiar`; base que andou, antes e durante a conferência; PR já fechado; chamada de subpasta; base com barra no nome; reescrita de endereço, filtro e ssh definidos pelo usuário; cópia com checkout esparso, conversão de fim de linha, proxy, poda e submódulos na configuração.

CT-5: fora de repositório, falha de `gh pr view`, de `gh repo view` e da leitura da base, base apagada, origin inacessível ou ausente, cabeça ou base que não chegam, sem ponto comum, token ausente, publicação que falha, worktree que não se cria, passo do CI que falha e interrupção na busca. Todas com mensagem, sem pasta temporária nem worktree sobrando.

Diferenças esperadas em relação à base:
- cópia com filtro (inclui o filtro que a instalação local de uma extensão de arquivos grandes grava) ou com reescrita de endereço própria passa a ser recusada, com o que fazer; o mesmo valor na configuração do usuário segue valendo;
- a falha da leitura nova da base para a execução com a mensagem do `gh`;
- a base que o GitHub informa e que não chega pela busca para a execução;
- some a linha `fatal:` do git antes da mensagem de cabeça ausente.

## Vermelho antes do verde
`bin/forge-testes --vermelho 1fb8d59926988a5947a5658b9f87210884cfef26 --modulos test_ci_local_rede_neutra` (rodada como root):

```
vermelho: base=1fb8d5992698 head=3f50e04f8566 módulos=test_ci_local_rede_neutra (restrito por --modulos)
revertidos à base: changelog.d/v052-ci-local-rede-neutra.md, scripts/ci-local
contagem: não prova (passa na base)=3; prova (API ausente)=1; prova (asserção)=11
```

Os três que passam na base são o da cópia comum e duas paradas que já existiam. No head, o módulo rodou 15 testes, todos verdes.

## Mutação
`bin/forge-mutante --cobertura --base 1fb8d59926988a5947a5658b9f87210884cfef26` saiu com 0: cada condição Python mudada tem mutante declarado. A rodada é a do CI do mesmo sha: os checks `mutação (specs do diff)` de `tests/mutantes/v052-ci-local-rede-neutra.json` e `tests/mutantes/v052-ci-local-rede-neutra-2.json` passaram. Não rodei a mutação nem a suíte aqui.

## Não verificado
A conferência não foi rodada sobre um PR de verdade nem publicou status.
