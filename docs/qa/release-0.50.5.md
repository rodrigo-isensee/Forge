---
tipo: qa
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 86350dfc397c3246f356402abe9436b1eb6c2a86
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-23
---
# QA: release-0.50.5 (leva da 0.50.5, delta dos mutantes das três guardas, E2.22)

Só o delta `7658e353..86350dfc` no domínio do QA: o PR 1672, com 48 linhas só de acréscimo em `tests/mutantes/release-0.50.5-mutantes.json` e `tests/test_forge_copia_deps.py`. Nenhum código de produção, teste existente, configuração ou invariante muda. O resto do parecer da leva segue valendo.

Aprovado. O delta não muda a conclusão da leva nem o recomendado A2: só declara os mutantes das três guardas que a catraca acusou (`bin/forge-check:2925`, `bin/forge-copia:689` e `bin/forge-copia:939`) e soma um teste.

- ci: 86350dfc397c3246f356402abe9436b1eb6c2a86 verde

No `commit:`, o run 51322548151 tem suíte 3.12 partes 1 a 10, teto de pulados, instalação e verificações longas com sucesso. O job `mutação (specs do diff)` (158549295873), lido no log, diz `base=317ddbba316c1e05d82dcbb6df52d92a2773501f` e os três mutantes `morreu`. À mão, o teste novo e os dois testes que as outras guardas citam: `Ran 3 tests`, `OK` (Python 3.14).

Afrouxamento real: **não**, nem no delta nem na leva. Contra a 0.50.4, a sonda da rodada anterior não achou bloqueio perdido, e o #1666 só soma uma recusa. `docs/regras/` e `tests/config.json` não mudam.

A prova detalhada dos três mutantes e da cobertura contra a homolog está em `docs/qa/release-0.50.5-mutantes.md` (E2.18), com a ressalva das duas linhas `isenta velha` de uma spec que o PR não toca. O veredito da catraca da promoção é o do PR dela.

A pendência do `denyWrite` do projeto novo segue recomendada (A2) e declarada no corpo do PR.

## Achados

- A2 (recomendado) templates/projeto/.claude/settings.json:38 · projeto novo na 0.50.5 nasce sem versao-nova e abertura no denyWrite e a migração não o alcança; pendência já com o dono, declarada no corpo do PR.

## Sobre os achados
As seções daqui em diante são da rodada E2.13 (`commit:` 7658e353, PR 1667) e seguem valendo.

- A3 (cache com conteúdo que levanta erro): fechado. Número de 5000 dígitos e JSON fundo não derrubam mais a prova de outro cache, em nenhuma posição medida.
- Segue como na 0.50.4: repositório git dentro do projeto, sem marcador próprio, com o marcador do projeto removido, não bloqueia.
- O A1 recomendado do parecer `docs/qa/v049-vd3-cache-invalido.md` (git de `<P>` com `OSError` sem teste) segue lá.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.22: as três guardas acusadas têm mutante morto | specs de `tests/mutantes/release-0.50.5-mutantes.json` (CI) | prova do doutor, cópia sem chave, modo seco | passou |
| E2.22: o teste novo passa sem mutante | `test_forge_copia_deps.Modelo.test_sem_chave_nao_vai_a_espera_mesmo_ligada` | versão ilegível, criação automática religada | passou |
| E2.13: o A3 fechou | CT-09 | número enorme, JSON fundo, lixo, vazio, não UTF-8, pasta | passou |
| E2.13: projeto 0.50.4 atualizado segue bloqueando com atraso provado | CT-08 | raiz, repo de dentro, subpasta, worktree, clone, sem marcador | passou |
| E2.13: a entrega conferida grava com a branch enviada | CT-10 | head na ponta do `origin`, uma vez só | passou |
| E2.13: recusa sem a branch enviada | CT-11 | ref forjada, `origin` sem resposta, ponta diferente | passou |
| E2.13: as entradas anexadas não deixam pendência | CT-06 | fragmentos, versão | passou |

## Cenários e resultado real
Projeto criado pelo `forge-init` da tag `v0.50.4` no scratchpad, sandbox ligado por `--ligar-sandbox`, atualizado pelo `forge-upgrade` do `commit:` (rc=0, `.forge/versao` 0.50.5, `versao-nova` e `abertura` no fim do `denyWrite`, árvore limpa). Depois, `forge-check pr x` pela CLI das duas versões; atraso provado é cache `defasado` com `ultima` 0.99.0.

CT-08, atraso só no cache do projeto:

| Onde | 0.50.4 | 0.50.5 |
|---|---|---|
| raiz, subpasta, repo git dentro | bloqueia | bloqueia |
| worktree ligada, clone da área | segue | bloqueia |
| marcador removido: raiz, worktree, clone | segue | bloqueia |
| marcador removido: repo git dentro | segue | segue |

CT-09, com um segundo cache inválido (7 conteúdos):

| Arranjo | 0.50.4 | 0.50.5 |
|---|---|---|
| atraso no projeto, inválido no outro (repo de dentro, worktree, clone, subpasta; 28 casos) | parte bloqueia; aviso, silêncio ou erro interno na worktree e no clone | bloqueia nos 28 |
| inválido no projeto, atraso no outro (worktree, clone; 14 casos) | bloqueia | bloqueia nos 14 |
| um cache só, inválido (raiz; 7 casos) | aviso, silêncio (pasta) ou erro interno (JSON fundo) | avisa nos 7 |

CT-10 e CT-11, head (`tests.test_selo_e_entrega.Entrega`, cinco testes novos e `test_cumpriu_grava_uma_vez`): `Ran 6 tests`, `OK`.

Testes à mão: `tests.test_vd3_sem_marca tests.test_selo_e_entrega tests.test_migracao_0_50_5 tests.test_changelog`: `Ran 417 tests`, `OK`. `scripts/conferir-release.py --base origin/main`: release 0.50.5, sem fragmentos pendentes.

### Vermelho antes do verde
`bin/forge-testes --vermelho 0945e1b5 --modulos test_selo_e_entrega,test_vd3_sem_marca`, rc=2:

```text
vermelho: [1/2] test_selo_e_entrega H 600.1 s, B 600.0 s; 1205 s no total
vermelho: [2/2] test_vd3_sem_marca H 9.6 s, B 10.3 s; 1225 s no total
vermelho: base=0945e1b581b4 head=7658e3532c3a módulos=test_selo_e_entrega,test_vd3_sem_marca (restrito por --modulos)
contagem: não prova (passa na base)=53; prova (asserção)=1; prova (exceção)=8; sem veredito=1
```

Os 9 que provam são do `test_vd3_sem_marca`. O sem veredito é o `test_selo_e_entrega` inteiro, que passou do prazo de 600 s. Para ele, repeti à mão numa cópia com o `bin/forge-check` de `0945e1b5`, só os cinco testes novos:

```text
test_ref_local_igualada_sem_envio_nao_grava ... FAIL (AssertionError: 0 != 1)
test_origin_sem_resposta_nao_grava ... FAIL (AssertionError: 0 != 1)
test_ponta_do_origin_diferente_do_head_nao_grava ... FAIL (AssertionError: 0 != 1)
test_sem_gravar_e_so_leitura_nao_dependem_do_origin ... ok
test_head_ja_gravado_sai_0_sem_o_origin ... ok
Ran 5 tests, FAILED (failures=3)
```

O teste novo do delta fixa comportamento que o código de produção já tem, sem mudança a reverter na base; o vermelho dele é o mutante de `bin/forge-copia:689`, morto no CI.

## O que não rodou
- No delta (E2.22): nem suíte nem mutação na estação; as duas lidas no CI do `commit:`.
- Rodada E2.13: `forge-mutante` das duas specs do #1670 recusado pelo semáforo da máquina nas duas tentativas (load1/nproc 1.00, teto 0.75): nada executado. A do #1666 não tentei. A evidência é a dos pareceres de QA desses PRs (CI), e o CI daquele head não rodou spec.
- `forge-mutante --cobertura --base 0945e1b5` (E2.13): as condições mudadas em `bin/forge-check` saem `coberta` (declarado, não provado). Os 16 trechos das três specs novas aparecem uma vez cada no head daquela rodada.
- Python 3.12: a estação não tem; as sondas e os testes locais rodaram em 3.14, e o 3.12 é o do CI.
- Suíte inteira: lida no CI.
