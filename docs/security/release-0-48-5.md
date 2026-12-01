---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: 0eca60a50a6c9d7c4ad1512be05766a2fe8f341a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: release-0.48.5, marca da 0.48.5 e leva contra a main (E2.4)

PR 1091, base develop 89723c6b, head revisado 0eca60a5. A leva é origin/main (3eaf3545, 0.48.4)..0eca60a5: 21 PRs mesclados (#1060 a #1086), 178 arquivos. Os commits depois de 0b152119 (código da marca) só acrescentam pareceres, e os depois do head (2dbcb0dc, 4f32d26c, 2190e92f) só os pareceres de devops, QA e review desta etapa.

- ci: 0eca60a50a6c9d7c4ad1512be05766a2fe8f341a verde

## Gatilhos
Gatilhos: na marca, nenhum (versão, CHANGELOG e fragmentos apagados); na leva, workflow de CI, hooks de controle, catraca, forge-check e regras afrouxadas com rótulo do dono, cada um com o parecer do próprio PR.

## O que foi conferido
- Marca (89723c6b..0eca60a5): só os dois manifestos (versão 0.48.4 para 0.48.5), o `CHANGELOG.md`, os 21 fragmentos apagados e pareceres; o merge dc7fb702 sem resolução manual. Detalhe no parecer da marca, `docs/security/v048-marca-0485.md` (aprovado, commit 0b152119, mesma árvore de código do head).
- CI do head: runs 46585578169 (CI), 46587559465 (Catraca) e 46587559466 (Espera), todos `pull_request`, headSha 0eca60a5, `success`; suítes 1/5 a 5/5, teto de pulados, baterias, instalação, catraca e conferência verdes.
- Pareceres de segurança da leva: os 21 PRs têm parecer próprio em `docs/security/`, todos `parecer: aprovado`. Para cada um, o merge simulado do `commit:` do parecer sobre a base real do merge (`git merge-tree --write-tree`) dá, nos arquivos de código do PR, a mesma árvore do merge na develop (diff vazio nos 21). Os 67 pareceres diretos das quatro pastas na leva têm frontmatter e estão aprovados.
- Workflow (`.github/workflows/ci.yml`, #1072): o passo novo grava a árvore do merge de teste (`git rev-parse`, saída hexadecimal do próprio run) e o passo do selo usa a saída por `env:`, sem interpolação no `run:`; só corre em `pull_request` com base develop; sem permissão, ação nem segredo novos. O reaproveitamento da suíte falha fechado sem selo, como revisado no parecer do #1072.
- Catraca da main contra a leva (`tests/catraca.py --modo regras --base origin/main --head 0eca60a5`, eventos simulados por `--eventos`, `--ultimo-push` e `--execucoes`, sem API): sem rótulo, rc 1 com 6 violações; com o rótulo `afrouxa-regra` do dono aplicado depois do último envio, rc 0 e as 6 liberadas. Nenhuma é de custo nem da classe que o rótulo não libera. As 6 e a origem: teste apagado `tests/test_conferencia_base_dono.py::VoltaComABaseDoDono.test_base_do_dono_no_base_sha_passa_como_no_entrega` (#1086); `.github/workflows/ci.yml` e `scripts/arvore-testada.py` (#1072); `bin/forge-check` (#1063, #1076, #1086); `hooks/conformidade.py` (#1071); `tests/catraca.py` (#1060). Os 5 avisos de valor esperado trocado (test_doutor, test_hooks, test_volta_por_delta) não barram e vêm de PRs com parecer.
- Rótulo `afrouxa-regra` (eventos da API): aplicado pelo dono de `tests/config.json`, por conta de gente e não por app, em #1060, #1063, #1070, #1071, #1072, #1076, #1082 (o último evento é `labeled`) e #1086, os oito da tabela do corpo do #1091. Todo arquivo protegido mudado na leva vem de PR dessa lista. #1074 e #1084 só acrescentam trechos de invariante.
- Segredos: varredura por padrão nas linhas acrescentadas da leva (token de forja, chave de nuvem, chave privada, token de chat, chave `sk-`): só duas ocorrências da chave-exemplo pública da documentação do provedor de nuvem, em fixture de teste do hook `aviso_segredo` marcada como exemplo. Não é credencial.

## Detalhe dos achados
Sem achado novo nesta leva. As três recomendações abertas na 0.48.4 seguem no head, fora do delta (G1.2) e não exploráveis aqui, porque os arquivos citados não mudam na leva: `tests/catraca.py:48` sem `hooks/_gh_api.py` em `PROTEGIDOS`; `scripts/promover-homolog.py:127`, parecer reprovado com linha em branco antes do `---`; `templates/projeto/docs/engineering/identidade-agentes.md:5`, texto do token. Ficam como cartão do tech-lead e não seguram a promoção.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O PR da main precisa do rótulo `afrouxa-regra` do dono, aplicado depois do último envio, para a catraca liberar as 6 violações acima (`R-CONFORMIDADE`; ADR 0008). Ferramentas: git, `gh` (checks, runs, eventos de rótulo), `tests/catraca.py`, varredura por padrão. Não estão no PATH: o varredor de segredos dedicado, o auditor de dependências, o SAST, os dois analisadores de workflow e o varredor de imagens (lacuna registrada).
