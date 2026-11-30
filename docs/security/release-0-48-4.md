---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.4
branch: melhoria/marca-0.48.4
commit: 4ba27e65bf5398069e46a346a48df7cb4ac61a00
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: release-0.48.4, marca da 0.48.4 e leva contra a main (E2.4)

PR 1062, base develop 1342718f, head revisado 4ba27e65. A leva é origin/main (24d716b5, 0.48.2) ..4ba27e65: 35 PRs mesclados (0.48.3 e 0.48.4), 276 arquivos. Os commits depois do head (f542baae, d6543a31, 793945fa) só acrescentam os pareceres de devops e de QA.

- ci: 4ba27e65bf5398069e46a346a48df7cb4ac61a00 verde

## Gatilhos
Gatilhos: na marca, nenhum (versão, CHANGELOG e fragmentos apagados); na leva, workflow de CI, hooks de controle, catraca, forge-check e regras afrouxadas com rótulo do dono, cada um com o parecer do próprio PR.

## O que foi conferido
- Marca (1342718f..4ba27e65): `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.48.4, seção `## [0.48.4] - 2026-11-30` no `CHANGELOG.md`, os 10 fragmentos apagados; `bin/forge-changelog conferir-release` rc 0 ("sem fragmentos pendentes"). Sem código, workflow nem hook.
- Pareceres de segurança da leva: 33 arquivos novos em `docs/security/`, todos `parecer: aprovado`. Para cada um, a árvore de código do `commit:` dele é igual à do head mesclado do PR (diff fora de docs/reviews, qa, devops, security e kanban vazio nos 33). Os dois PRs sem parecer próprio não têm gatilho: o #1038 só muda `docs/hooks.md` e um fragmento (o texto foi refeito no #1053, com parecer), o #1048 só grava os pareceres da 0.48.3. Os 103 pareceres diretos das quatro pastas na leva têm frontmatter e estão aprovados; os dois `.md` livres de docs/devops não têm campo `parecer:`.
- Workflows (`.github/workflows/ci.yml`, `espera.yml` novo): toda expressão do evento chega ao shell por `env:`, sem interpolação no `run:`; `espera.yml` usa `pull_request` (não `pull_request_target`), sem checkout, `contents: read` no topo e `actions: read` e `statuses: write` só no job, que roda só para PR do próprio repositório e fora do Dependabot; ações novas fixadas por SHA. O reaproveitamento da suíte (CI-SEM-REPETIR) só vale para envio do mesmo repositório com a base develop, falha fechado e foi revisado no #1015 (rotulado pelo dono).
- Catraca da main contra a leva (`tests/catraca.py --modo regras --base origin/main --head 4ba27e65`): sem rótulo, rc 1 com 7 violações; com o rótulo do dono depois do último envio (eventos simulados), rc 0 e as 7 liberadas. Nenhuma é de custo nem da classe que o rótulo não libera. A guarda apagada `hooks/pesado.py:88(base)` (a seção "Aguardando o dono") e o teste apagado `tests/test_pesado_fila.py::Fila.test_aguardando_o_dono_so_na_secao` vêm do #1040 (`[afrouxa-regra: R-TETO, parte pesado]`, decisão do dono de 29/11). As 5 mudanças em arquivo protegido (`ci.yml`, `espera.yml`, `bin/forge-check`, `hooks/conformidade.py`, `tests/catraca.py`) vêm de PRs rotulados.
- Rótulo `afrouxa-regra` nos PRs da leva que tocam controle (#1011, #1015, #1031, #1032, #1036, #1040, #1041, #1054, #1057): aplicado pelo dono de `tests/config.json`, por conta de gente, não por app (eventos da API). O #1019 mudou `tests/catraca.py` sem rótulo, por ser só acréscimo a `PROTEGIDOS` (constante monotônica), como registra o parecer dele.
- Segredos: varredura por padrão no diff inteiro da leva (token de forja, chave de nuvem, chave privada, token de chat): nada.

## Detalhe dos achados
Sem achado novo nesta leva. Três recomendações de pareceres da leva seguem abertas no head. Nenhuma é explorável aqui: o arquivo citado não muda na leva, ou não há parecer na forma que dispara. Ficam como cartão do dono, fora do delta da marca (G1.2), e não seguram a promoção.
- `tests/catraca.py:48`: `hooks/_gh_api.py` fora de `PROTEGIDOS`, A1 de `v048-catraca-modulos-controle`. Não muda na leva. Dono: tech-lead.
- `scripts/promover-homolog.py:127`: parecer reprovado com linha em branco antes do `---` em docs/devops ou docs/security sai da conta (o `forge-check pr` ainda o lê). É o A1 de `v048-promover-so-parecer-2`. Na leva não há parecer assim. Dono: tech-lead.
- `templates/projeto/docs/engineering/identidade-agentes.md:5`: o resumo ainda diz que o token fica "fora do alcance do agente", A1 de `v048-bp9-identidade-agentes`. Só texto. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O PR da main precisa do rótulo `afrouxa-regra` do dono, aplicado depois do último envio, para a catraca liberar as 7 violações acima. Ferramentas: git, `gh` (checks, runs, eventos de rótulo), `tests/catraca.py`, `bin/forge-changelog`, varredura por padrão. O varredor de segredos dedicado, o SAST e os analisadores de workflow não estão no PATH (lacuna registrada).
