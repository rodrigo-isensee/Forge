---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: f3c25206fd846186317c4f7dbef2d4c3d1bb7433
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-22
---
# QA: v049, `deps --selar` promove a espera conferida a modelo (PR 1658, E1.3358, volta 1)

- ci: f3c25206fd846186317c4f7dbef2d4c3d1bb7433 verde
<!-- gh pr checks 1658: suíte 10/10, mutação, catraca, instalação e verificações longas passaram; só `bateria (espera parecer)` pendente. -->

Reprovado: uma instalação completa do npm real é recusada (A1). O resto do delta `32fb100f1..f3c25206f` passou. Não afrouxa: a falha é para o lado seguro, a cópia nova instala a própria.

## Achados
- A1 (bloqueante) bin/forge-copia:752 · `npm ci` completo com `sharp` e `@tailwindcss/oxide` (Linux x64) é recusado: falta `@emnapi/runtime` e `tslib`. A citação vale pelo nome, mas o presente que cita usa a cópia aninhada. Resolver a citação a partir de quem cita.
- A2 (recomendado) bin/forge-copia:791 · A guarda compara nome e sha, não o tipo: conferência que é link na lista (alvo igual ao sha do arquivo) e vira arquivo antes da leitura é promovida, e a âncora guarda o link. Exigir tipo arquivo.
- A3 (recomendado) bin/forge-copia:861 · Segue aberto, cortado para o segundo PR: `--selar --seco` diz `promoveria` quando o destino ou a âncora já existe, e a promoção real recusa.

## A1: passos, esperado, obtido
`package.json` mínimo: `dependencies` com `sharp@^0.34`, `devDependencies` com `@tailwindcss/oxide@^4`. npm 11.21.3, node 24.23.0, `npm install --package-lock-only` e `npm ci --ignore-scripts`.

- Esperado: instalação completa promovida (requisito da revalidação e critério de reversão do PR).
- Obtido: 15 de 50 entradas presentes, `sem_explicacao` devolve `['node_modules/@emnapi/runtime', 'node_modules/tslib']`.
- Pelo fluxo real (`--instalar`, depois `deps --selar`, com o `instalar.json` do node-react), com mais `vite`, `esbuild`, `lightningcss`, `eslint` e outros: `presentes 122 de 243; recusada <chave>: .package-lock.json: falta 2 de package-lock.json ('node_modules/@emnapi/runtime')`.
- Causa: `@tailwindcss/oxide-wasm32-wasi` é instalado, tem `@emnapi/runtime` e `tslib` aninhados e os cita pelo nome. A cópia do topo, ausente, fica como "citada".
- Separados, `sharp`, `@tailwindcss/oxide` e `tailwindcss` com `@tailwindcss/vite` e `vite` não deixam ausência sem explicação.
- A conferência anterior, de um sentido (`confere`), devolve verdadeiro para este par: a recusa nasceu no delta.
- Efeito: o projeto com essa combinação nunca ganha modelo, e a espera recusada ocupa a chave até o P4.

## A2: sonda
`.marca` trocada por link cujo alvo é o sha256 do conteúdo honesto, manifesto coerente; o arquivo volta logo depois do `manifesto` e antes de `ler_teto`. Saída: `promovida <chave>`, com a âncora `['.marca', 'l']`. Sem a troca no meio: `recusaria ... ilegível (OSError ... '.marca')`. Recomendado porque quem escreve na espera já pode declarar no arquivo de conferência o que não instalou.

## O que a rodada anterior não testou
| Critério | Prova | Fronteira protegida | Resultado |
|---|---|---|---|
| instalação sem as dependências de dev | npm real: `NODE_ENV=production`, `npm_config_omit=dev`, `.npmrc` com `omit=dev` | 9 de 243 presentes | recusadas, passou |
| instalação sem os opcionais | npm real: `npm_config_omit=optional` | binário da plataforma | recusada (`@esbuild/linux-x64`), passou |
| troca da conferência no meio | `test_conferencia_trocada_entre_o_walk_e_a_releitura_recusa` e sonda de tipo | arquivo trocado, link | conteúdo passou; tipo é o A2 |
| completa promovida: workspaces, `overrides`, peer opcional | npm real | 9 de 36 presentes | promovida e a cópia nova usou o modelo, passou |
| completa promovida: `sharp` com `@tailwindcss/oxide` | npm real | dependência aninhada | **falhou (A1)** |

O A2 da rodada anterior (`packages` vazio) está corrigido: agora recusa. O resto do parecer do `32fb100f1` segue valendo.

## Testes e vermelho antes do verde
`python3 -m unittest tests.test_forge_copia_deps`: 89 testes, OK.

`bin/forge-testes --vermelho 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff --modulos test_forge_copia_deps`, rc=0:

```
vermelho: base=32fb100f1fc1 head=f3c25206fd84 módulos=test_forge_copia_deps (restrito por --modulos)
contagem: não prova (passa na base)=80; prova (asserção)=8; prova (exceção)=1
```

O commit `17480286a` (ataques) vem antes do código.

## Mutantes
`bin/forge-mutante --processos 1 --base 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff` nas nove specs `tests/mutantes/v049-copia-selar-promove*.json`, rc=0:

```
base=32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff mb=32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff rev=f3c25206fd846186317c4f7dbef2d4c3d1bb7433
66 linhas "morreu" (4 delas com "(erro)"), nenhum sobrevivente nem sem veredito
```

`bin/forge-mutante --cobertura --base 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff`, rc=0: toda linha de guarda mudada saiu `coberta`. Nenhum teste cobre o A1 nem o A2.
