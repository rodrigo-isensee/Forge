---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-modulos-controle
commit: 2981084066abc589914b99b6443700970358eca4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.453, PR #1019, 1ª rodada no head 29810840)

Escopo: MODULOS-DE-CONTROLE-FORA-DA-CATRACA (E14.429). `bin/forge_autorizacao.py` e `bin/forge_tamanho.py` entram em `PROTEGIDOS` (`tests/catraca.py:48-51`); teste novo `PoliticaDeConformidade.test_modulos_do_resultado_e_da_autorizacao_do_forge_check_sao_protegidos` (`tests/test_catraca.py:2429`); mutantes M1 e M2 (`tests/mutantes/v048-catraca-modulos-controle.json`). Diff lido inteiro (4 arquivos, +27/-1) contra a base `1e2ac34505f7679905c3bcd92c5c69095bc10f79`.

- ci: 2981084066abc589914b99b6443700970358eca4 verde

## Gatilhos
Gatilhos: controle do Forge (catraca, lista de caminhos protegidos pelo rótulo do dono, R-CONFORMIDADE)

## Resultado
- O furo fecha: o `forge-check` carrega `forge_tamanho` (`bin/forge-check:1539`, `:1563`, `:1584`, cálculo do tamanho que entra no resultado do `pr`) e `forge_autorizacao` (`bin/forge-check:11942`, a concessão) por `modulo_do_bin` (`bin/forge-check:11520`). Sem o rótulo, mudar qualquer um dos dois numa branch passava na catraca; agora `regra_protegidos` (`tests/catraca.py:1216`) acusa `R-CONFORMIDADE: mudança em <arquivo>`. Conferido pela sonda local (Provas abaixo) e pelo teste novo.
- O PR passa sem o rótulo, e é correto: a mudança em `tests/catraca.py` é só acréscimo de literais a `PROTEGIDOS`, constante de `MONOTONICAS` (`tests/catraca.py:1223`), caminho S2 de `acrescimo_inerte` (`tests/catraca.py:1282`); vale a lista da base, então o próprio PR não se beneficia da lista nova. Endurecimento estrito, sem afrouxar nada.
- Teste e mutantes: o teste exige o prefixo `R-CONFORMIDADE` e o texto da violação para cada módulo; aplicados à mão, M1 e M2 fazem o teste falhar (mutantes mortos).
- Varredura da família (módulos locais carregados por um arquivo protegido): no caminho do resultado do `pr` e da concessão, os módulos são `forge_pareceres` (já protegido), `forge_tamanho` e `forge_autorizacao` (este PR). Fora desse caminho, o único módulo carregado por um controle protegido que segue sem proteção é `hooks/_gh_api.py` (A1).

## Achados
- A1 (recomendado) tests/catraca.py:50 · hooks/_gh_api.py fica fora de PROTEGIDOS, mas hooks/parecer.py:46 (protegido) importa dele expande e textos_do_gh_api, que decidem se um comando gh api só lê; mudá-lo numa branch passa sem o rótulo (sonda: violações vazias). Incluí-lo em PROTEGIDOS e no subTest do teste novo.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `hooks/parecer.py:46` (`from _gh_api import expande, textos_do_gh_api`); `expande` decide em `hooks/parecer.py:487`, `:683`, `:757` e `:812` se um argumento do `gh` é incerto, o que leva ao bloqueio ou à liberação. `PROTEGIDOS` (`tests/catraca.py:48-51`) cobre `hooks/parecer.py`, `hooks/_comum.py` e `hooks/conformidade.py`, mas não `hooks/_gh_api.py`. Caminho de ataque: um agente com escrita numa `melhoria/*` (ou um erro de autoria) troca `expande`/`textos_do_gh_api` para tratar uma escrita por `gh api` como leitura; o PR passa pela catraca sem o rótulo do dono, só com os pareceres dos agentes, e o hook `parecer` da versão seguinte deixa passar o que hoje bloqueia. É a mesma classe do furo que este PR fecha (módulo de controle importado por um arquivo protegido), fora do delta: sem exploração provada aqui, fica `recomendado` (proporcionalidade). Severidade: média. Correção mínima: acrescentar `"hooks/_gh_api.py"` a `PROTEGIDOS` em `tests/catraca.py` (S2, passa sem rótulo) e o caminho ao laço do teste novo em `tests/test_catraca.py:2432`, com um mutante a mais. A lista completa de módulos locais carregados por arquivos protegidos, para quem corrige: `hooks/_comum.py` (protegido), `hooks/parecer.py` (protegido), `hooks/conformidade.py` (protegido), `hooks/_gh_api.py` (falta), `hooks/agentes.py` (carregado pelo `forge-check` em `bin/forge-check:507`, `:5385`, `:5408`, só para listar agentes; fora do caminho do resultado), `bin/forge_pareceres.py` (protegido), `bin/forge_tamanho.py` e `bin/forge_autorizacao.py` (este PR), e os demais `bin/forge_*.py` de `modulo_do_bin` (`forge_comparar`, `forge_corrigidos`, `forge_decisor`, `forge_dono`, `forge_dora`, `forge_estado`, `forge_fontes`, `forge_medidas`, `forge_onde`, `forge_pronto`, `forge_provas`, `forge_run`, `forge_transcricao`, `forge_voltas`, `forge_governanca`), que não entram no resultado do `pr` nem na concessão. Esforço: P. Dono: autor do PR (tech-lead) ou cartão na faixa da catraca, a critério do Jarvis.

**Pendente registrado (fora deste PR, faixa do forge-check):** `escritor_do_resultado` (`bin/forge-check:2062-2065`) assina o resultado com o sha256 só do próprio `bin/forge-check`; os módulos que ele carrega (`forge_tamanho`, `forge_autorizacao`, `forge_pareceres`) não entram no hash. Uma cópia com o `forge-check` idêntico e um desses módulos alterado grava resultado e concessão com o mesmo escritor que o hook aceita. Este PR fecha a entrada pela branch (o rótulo); o resultado e a concessão só deixam de ser forjáveis localmente quando o hash cobrir também os módulos carregados.

**Observação para a matriz da catraca (sem achado):** outros hooks que bloqueiam (`hooks/agentes.py`, `hooks/pesado.py`, `hooks/quadro.py`, `hooks/ordens_teto.py`) também ficam só em `SENSIVEIS`; o texto de `msg_protegido` (`tests/catraca.py:1203`) fala em "os hooks que decidem o bloqueio". Decidir se a dimensão "hook que bloqueia" entra em `PROTEGIDOS` é de política (R-DECISAO), não deste PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff, sonda local com a fixture `Repo` de `tests/test_catraca.py`, teste novo rodado e os mutantes M1 e M2 aplicados à mão. Segredos: o diff não traz credencial nem valor sensível. A suíte inteira ficou com o CI do head.
