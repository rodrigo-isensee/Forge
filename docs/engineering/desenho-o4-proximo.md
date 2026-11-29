---
tipo: engenharia
pedido: v048
etapa: E14.244
branch: melhoria/v048-desenho-o4
base: a25d07abb9cfad269a439d2a9addc957d5d4b762
autor: tech-lead
data: 2026-11-29
---
# Desenho do O4-PROXIMO-SO-DO-DONO: `forge-check proximo` só manda ao dono main, custo, trava e escopo

Ordem do dono de 28/11 21:44, item 4, cartão `O4-PROXIMO-SO-DO-DONO`. Só desenho: nenhum código nesta branch. Base lida: `origin/develop` em `a25d07ab` (o #978, de que o cartão dependia, entrou em 29/11 08:39).

## O que o `proximo` faz hoje (develop `a25d07ab`)
- `cmd_proximo` (`bin/forge-check:8901`) não tem linha "ao dono". A única saída que leva ao dono é o bloqueio genérico de `bin/forge-check:8949`: todo cartão do pedido na coluna `Aguardando o dono` (`ESPERAS_DO_PROXIMO`, `:8538`) vira `proximo: bloqueio: cartão em Aguardando o dono`, seja qual for o motivo. O Jarvis lê "bloqueio" e para à espera do dono, mesmo quando o motivo é algo que ele mesmo decide pela regra (descrição de PR, ordem de fila, junção de cartões, recomendação técnica).
- `passo_do_item` (`:8780`) já dá dono `autor`, `coordenador` ou `forge:tech-lead`, nunca o usuário. Não muda.
- O painel tem formato fixo em `docs/regras/R-DECISAO.md`, "Complemento: painel Aguardando o dono" (Obs `origem; ação; comando; destrava`), sem dizer **por que** a ação é do dono.
- Já existe classificador de peso por palavra solta (`PESOS` em `bin/forge_dono.py:512`, para `decisoes --abertas`). Não serve aqui: palavra solta (`escopo` numa frase qualquer) mandaria ao dono o que não é dele. A classe tem de ser declarada.

## A decisão de desenho
O cartão em `Aguardando o dono` declara a classe na Obs: `dono: main|custo|trava|escopo` (vocabulário fechado, uma classe). O `proximo`:

| Cartão do pedido em `Aguardando o dono` | Saída |
|---|---|
| com `dono: main`, `custo`, `trava` ou `escopo` | `proximo: bloqueio: cartão em Aguardando o dono` (a linha de hoje, sem mudança) e `proximo: ao dono: <classe> · <ID>` |
| sem `dono:`, ou com valor fora das quatro | sem bloqueio; `proximo: passo: decida pela sua recomendação e registre (<ID> sem classe do dono: main, custo, trava, escopo; forge-check decisoes registrar)` |
| `Bloqueado` e `Sem credencial` | como hoje (não são o canal do dono que a ordem trata) |

Leitura das classes, para o texto da regra:
- **main:** o merge `homolog` → `main` e o rótulo `afrouxa-regra` no PR da `main` (`R-MAIN`).
- **custo:** dinheiro real (`R-CUSTO`).
- **trava:** arquivo travado ou do dono (patch que só ele aplica), configuração do ambiente que só ele roda, e regra ou revisão que impede uma ordem dele (a regra nova de 29/11: "me avise na hora, com o motivo e a opção de mudar a regra"). O rótulo `afrouxa-regra` na `develop` e na `homolog` **não** é `trava` depois da decisão do dono de 29/11 (opção A): é do time com as três revisões aprovadas no head. Isso entra no texto pelo E14.236 (`R-LIMITES`), não aqui.
- **escopo:** mudar o escopo do pedido ou a decisão de produto (`R-DECISAO`).

O `proximo` segue só leitura e sem rede; nenhum portão lê a saída dele. A classe declarada errada é erro de quem moveu o cartão, visível no quadro; a ferramenta não tenta adivinhar.

Fora deste desenho, de propósito:
- **Tipos da `PERGUNTA AO DONO`** (`TIPOS_DA_PERGUNTA`, `bin/forge_dono.py:142`: `contradicao`, `duas-leituras`, `vale-o-achado`, `nenhuma-serve`, `afrouxa-regra`, `main`, `custo`). Estreitar para as quatro classes cortaria `contradicao`, que é o canal da regra do dono de 29/11 (regra que impede ordem). A ordem fala do `proximo`; mexer nas perguntas é outro cartão, com decisão do dono.
- **Recusar no `forge-check movimento`** a entrada em `Aguardando o dono` sem `dono:`: seria uma trava nova (`R-DECISAO` pede medida antes). Proposta só se a medida abaixo mostrar cartões sem classe depois de uma semana.

## PR-1 (único): `proximo` separa o que é do dono do que o Jarvis decide

**Comportamento único:** cartão do pedido em `Aguardando o dono` só sai como bloqueio e `ao dono` com a classe `main`, `custo`, `trava` ou `escopo`; sem ela, sai passo do Jarvis.

**Branch:** `melhoria/v048-o4-proximo-so-do-dono`, base `develop`. **Classe:** C (`bin/forge-check` está em `PROTEGIDOS`, `tests/catraca.py:48`): review, QA e segurança.

| Arquivo | O que muda | Linhas de código (estimativa) |
|---|---|---|
| `bin/forge_dono.py` | `CLASSES_DO_DONO = ("main", "custo", "trava", "escopo")`, `CLASSE_DO_DONO = re.compile(r"(?<![\w-])dono:\s*(main\|custo\|trava\|escopo)(?![\w-])")` sobre o texto sem acento e em minúsculas, e `classe_do_dono(celulas) -> str \| None` (a primeira classe das células do cartão; nenhuma, `None`) | ~12 |
| `bin/forge-check` | em `cmd_proximo`, troca a linha `:8949`: os cartões do pedido (as células, não só a coluna: `quadro_por_coluna`, a mesma leitura de `colunas_do_pedido`) em `aguardando o dono` passam por `modulo_do_bin("forge_dono").classe_do_dono`; com classe, o bloqueio de hoje mais `proximo: ao dono: <classe> · <ID>`; sem classe, a linha de passo da tabela acima, que entra **antes** dos bloqueios (fica dentro do teto de 40 linhas, como o passo de hoje). `Bloqueado` e `Sem credencial` pela linha de hoje. Docstring de `cmd_proximo` com uma frase do comportamento | ~20 |
| `tests/test_proximo.py` | classe nova `ProximoSoDoDono` e o fixture de `test_so_leitura_e_bloqueio_do_quadro` (`:151`) ganha `dono: trava` na Obs; a asserção dele fica igual (nenhuma conferência some) | testes |
| `tests/test_forge_dono.py` | `classe_do_dono`: as quatro classes, com e sem acento e caixa; `dono: rotulo` e `dono:custo-extra` dão `None`; `sem dono` dá `None` | testes |
| `tests/mutantes/v048-o4-proximo-so-do-dono.json` | um mutante por guarda (abaixo) | spec |
| `docs/regras/R-DECISAO.md` | "Complemento: painel Aguardando o dono": a Obs ganha `dono: <main\|custo\|trava\|escopo>`; sem a classe o cartão não é do dono, e o `forge-check proximo` manda o Jarvis decidir pela recomendação e registrar. Uma frase com a leitura das quatro classes | documentação |
| `changelog.d/v048-o4-proximo-so-do-dono.md` | `bin/forge-changelog novo melhoria "forge-check proximo só manda ao dono main, custo, trava e escopo (classe dono: na Obs do painel); o resto vira passo do Jarvis pela recomendação (v048 E14.244)"` | documentação |

**Tamanho:** ~32 linhas de código (teto 150), fora testes e documentação; 7 arquivos, dentro do teto de 10.

**Testes vermelhos na base `a25d07ab`** (todos em `tests/test_proximo.py`, classe `ProximoSoDoDono`, pelo `self.proximo()` do fixture de hoje):
1. `test_cartao_sem_classe_vira_passo_do_jarvis`: cartão `K-1` do `p1` em `Aguardando o dono` com Obs `—` → `proximo: passo: decida pela sua recomendação e registre (K-1 …` presente e `proximo: bloqueio: cartão em Aguardando o dono` ausente. Na base, falha: o bloqueio sai e o passo não.
2. `test_cada_classe_do_dono_bloqueia_e_diz_a_classe`: para `main`, `custo`, `trava`, `escopo` (subTest), Obs `dono: <classe>` → o bloqueio de hoje e `proximo: ao dono: <classe> · K-1`. Na base, falha pela linha `ao dono`.
3. `test_classe_fora_do_vocabulario_nao_vai_ao_dono`: `dono: rotulo`, `dono: custos`, `sem dono: custo` (o `dono:` precedido de palavra com hífen, `pre-dono: custo`) → passo do Jarvis, sem bloqueio. Na base, falha pelo bloqueio.
4. `test_bloqueado_segue_como_hoje`: cartão em `Bloqueado` sem classe → `proximo: bloqueio: cartão em Bloqueado`, sem passo do Jarvis. Na base, passa (guarda contra regressão; o mutante 3 abaixo o faz falhar).
5. `test_classe_de_outro_pedido_nao_conta`: cartão `K-2` do `p2` com `dono: custo` e `K-1` do `p1` sem classe → para `p1`, só o passo do Jarvis. Na base, falha pelo bloqueio do `K-1`.

**Guardas novas e mutantes** (`tests/mutantes/v048-o4-proximo-so-do-dono.json`, um por linha, cada um morto por um teste de comportamento acima, nunca por leitura da fonte):
| Guarda | Mutante | Morto por |
|---|---|---|
| `bin/forge_dono.py`, `classe_do_dono`: `return m.group(1) if m else None` | `if m` → `if True` (quebra no `None.group`) ou devolve `"trava"` no ramo falso | testes 1 e 3; `test_forge_dono` |
| `bin/forge_dono.py`, o lookbehind `(?<![\w-])` de `CLASSE_DO_DONO` | sem o lookbehind | teste 3 (`pre-dono: custo`) |
| `bin/forge-check`, `cmd_proximo`: o filtro `_sem_acento(coluna) == "aguardando o dono"` que separa o painel do dono de `Bloqueado` | `==` → `in ESPERAS_DO_PROXIMO` | teste 4 |
| `bin/forge-check`, `cmd_proximo`: `if classe` (bloqueio e `ao dono`) contra o passo do Jarvis | `if classe` → `if True` | testes 1 e 3 |
| `bin/forge-check`, `cmd_proximo`: o filtro do pedido do cartão (`id_do_pedido(c) in ids`) | sem o filtro | teste 5 |

A lista de guardas é a mesma do QA (`skills/qa-testing/SKILL.md`, "Mutantes declarados"). Antes do push o autor roda `bin/forge-mutante --cobertura --base <Base-sha>`, a catraca (`python3 tests/catraca.py --base origin/develop`), `tests/test_hooks_volta_corpus.py` e os afetados (`bin/forge-testes --listar bin/forge-check bin/forge_dono.py`; acima de ~1.000 testes, só catraca, custo e `test_proximo`, `test_forge_dono`, pela ordem do dono de 28/11 11:19).

**Arquivo travado ou do dono:** nenhum é do dono (nada em `.githooks/`, `.github/`, `.claude/`, `.forge/`). `bin/forge-check` é protegido pela catraca: o PR pede o rótulo `afrouxa-regra` (sem ele, espera pendente desde o #990). Pela decisão do dono de 29/11 (opção A), na `develop` o rótulo é do time com as três revisões aprovadas no head; até o E14.236 (`R-LIMITES`) entrar na `develop`, a ferramenta ainda confere a regra antiga e o rótulo continua do dono. O PR **não** afrouxa regra: o `proximo` é só leitura e nenhum portão lê a saída; a regra de que o Jarvis decide o que não é custo, afrouxamento nem escopo já vale (`R-DECISAO` (c) e decisões do dono de 28/11 13:22 e 13:25). `docs/regras/R-DECISAO.md` está nos `invariantes` (`tests/config.json`): o PR só acrescenta texto e não tira trecho protegido.

**Arquivo em PR aberto** (conferido com `gh pr list` em 29/11, e a lista do brief):
- `bin/forge-check`: na lista do brief. Hoje no GitHub só está no #992 (promoção `develop` → `homolog` da 0.48.1, que não é item de melhoria) e o #978, a dependência do cartão, já entrou. Qualquer branch preparada que toque `bin/forge-check` (O2, M2-MOVER-VARIOS) vai antes ou depois, no mesmo agente (diretriz 33); o PR-1 só abre com nenhum outro PR aberto em `bin/forge-check`.
- `bin/forge_dono.py`, `tests/test_proximo.py`, `tests/test_forge_dono.py`, `docs/regras/R-DECISAO.md`: fora de PR aberto e fora da lista do brief.
- Nenhum dos arquivos do PR-1 está em `bin/forge-testes`, `tests/catraca.py`, `bin/forge-vigiar-ci`, `docs/indice-forge.md` (a primeira linha da doc de `forge_dono.py` não muda; o índice gerado fica igual), `hooks/pesado.py`, `scripts/jarvis-forge`, `CHANGELOG.md`, `docs/regras/R-LIMITES.md`, `tests/config.json` ou `skills/briefs-e-conferencia`.

**Commit e envio do PR-1:** um commit `feat(proximo): só manda ao dono main, custo, trava e escopo; o resto vira passo do Jarvis (v048 E14.244)`, `git push origin melhoria/v048-o4-proximo-so-do-dono` em segundo plano com o `rc=` esperado no mesmo turno; PR em rascunho pelo comando de abrir PR com o modelo (`.github/pull_request_template.md`, seções "Projeto de origem" e "Como medir"); descrição pelo Jarvis.

## Ordem dos PRs
1. **E14.236 (ROTULO-PELO-TIME)** entra antes, se puder: não toca os arquivos do PR-1 (`docs/regras/R-LIMITES.md`, skill da conferência) e destrava o rótulo do PR-1 pelo time. Não é dependência de código: sem ele, o PR-1 só espera o rótulo do dono.
2. **PR-1** (`melhoria/v048-o4-proximo-so-do-dono`), quando nenhum outro PR aberto tocar `bin/forge-check`.
3. Depois, por medida e não agora: a recusa no `forge-check movimento` sem `dono:`, só se a medida mostrar cartão sem classe no painel.

## Como medir e reverter
- **Medida (uma semana depois do merge):** cartões no painel `Aguardando o dono` sem `dono:` (meta 0) e perguntas ao dono fora das quatro classes por dia (contagem do `forge-check decisoes --abertas` antes e depois).
- **Reversão:** se o dono receber menos do que deve (um item de custo, main, trava ou escopo decidido pelo Jarvis sem ele), reverter o PR-1 volta o bloqueio genérico de hoje; o texto do `R-DECISAO` sai junto.
