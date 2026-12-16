---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-instalar-subpasta
commit: 27a1f306ced843b64a8d5afca66a183152412791
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2377, revalidação do PR 1531 na volta E1.2373, corte C5)

## Sondas

## Parecer
Aprovado. A volta E1.2373 fecha os dois bloqueantes da rodada anterior (A1 em `stacks/node-react/pronto.md:17` e A2 em `docs/adr/0001-nucleo-neutro-e-pacotes-de-stack.md:22`, reprovados em a24cf832 sobre 8f230903). A mudança do `--ignore-scripts` está correta e tem teste de comportamento. Esta instância substitui a do review anterior e não é a autora da volta.

**Delta lido (H3).** `forge-check parecer delta docs/reviews/v049-copia-instalar-subpasta.md`, intervalo 8f230903..27a1f306. No domínio do review entram `changelog.d/v049-copia-instalar-subpasta.md`, `docs/adr/0001-nucleo-neutro-e-pacotes-de-stack.md`, `stacks/node-react/instalar.json`, `stacks/node-react/pronto.md`, `tests/mutantes/v049-copia-instalar-subpasta-2.json`, `tests/mutantes/v049-copia-instalar-subpasta-4.json` e `tests/test_forge_copia.py`. Os outros commits do intervalo são os pareceres. Só li esses arquivos, e só o trecho que o diff toca.

**A1 anterior (pronto.md:17): fechado.** A linha descreve agora os dois lockfiles e a ordem fixa: a raiz, as subpastas em ordem alfabética e, em cada pasta, `pnpm-lock.yaml` antes de `package-lock.json`. Conferi essa ordem com a de `achar_lockfile` (`bin/forge-copia:302`), em que o laço das pastas fica por fora e o de `detecta` por dentro: as duas batem. O texto diz que só o primeiro instala, na pasta dele, e dá o comando de cada lockfile. Também diz que, com o `package-lock.json`, os scripts não rodam, e cita a saída quando faltar build (`npm rebuild <pacote>`, `npx prisma generate`), como pedia o recomendado do `node-backend`.

**A2 anterior (ADR 0001:22): fechado.** A forma do `instalar.json` passa a ter a chave `por_lockfile`, opcional, que mapeia um lockfile para a lista de argv que troca `comandos`. A linha também diz que o comando roda na pasta do lockfile achado, que pode ser a raiz da cópia ou uma subpasta direta. A descrição bate com `argvs` e `instalar` em `bin/forge-copia`.

**`--ignore-scripts` (A1 da segurança).** A mudança é uma única linha em `stacks/node-react/instalar.json`, sem mudar código de `bin/`. A mensagem do changelog acompanha a mudança. Dois testes de leitura da spec cobrem a flag: `test_todo_instalar_json_usa_modo_congelado_ou_hash_e_detecta_o_lockfile`, que passa a exigir a flag em todo `npm ci` de qualquer stack, e `test_node_react_instala_o_package_lock_com_npm_ci`. O teste de comportamento novo é `Subpasta.test_package_lock_em_subpasta_instala_sem_rodar_script_de_dependencia`. Ele instala de verdade, sem rede (`npm_config_offline`, dependência `file:` com link), um `package-lock.json` em subpasta cuja dependência tem `postinstall` que gravaria uma marca. Depois confere que `web/node_modules/dep` existe e que a marca não existe. Esse teste prova o comportamento, e não apenas o texto da spec. A spec nova `tests/mutantes/v049-copia-instalar-subpasta-4.json` tira a flag e lista os três testes. A spec `-2.json` foi realinhada à nova linha do `instalar.json`, no mesmo commit. O vermelho antes do verde do teste da sonda e a morte do mutante ficam com o QA (E1.2378). O fechamento do ataque fica com a segurança (E1.2379).

**Fora do meu parecer, citado.** O ramo `pnpm install --frozen-lockfile` não leva flag equivalente. Se os scripts de dependência rodam nele, isso depende da versão do pnpm, e a questão cabe à segurança, que não pediu esse ponto nesta volta. O recomendado A3 da rodada anterior (`bin/forge-init:69` ignora `por_lockfile`) continua como cartão, fora do delta.

**Provas desta rodada.** Rodei `python3 -m unittest tests.test_forge_copia.Subpasta tests.test_forge_copia.Instalar` com ambiente limpo (`env -i`, node e npm no PATH): 28 testes, OK, incluído o teste novo da sonda. Tentei rodar `bin/forge-mutante` na spec `-4.json`, mas a máquina estava acima do teto de carga (semáforo saiu 3) e nada foi executado. Por isso cito o CI do head: as pernas `mutação (specs do diff)` de `v049-copia-instalar-subpasta.json`, `-2.json`, `-3.json` e `-4.json`, e as de `v0476-stack-deps.json` e `-2.json`, passaram. `catraca (conferência)` também passou. Não rerrodei a suíte: o run 49617651367 é do head 27a1f306, e todos os checks estão verdes, fora `bateria (espera parecer)`, que aguarda os pareceres.

- ci: 27a1f306ced843b64a8d5afca66a183152412791 verde
