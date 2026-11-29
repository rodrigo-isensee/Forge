---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-seg-recomendado-fontes
commit: 6ac0e9211dfdc7bfc95d06b4f80bb4969583a071
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1020, E14.440, 1ª rodada)

Gatilhos: controles do Forge (`docs/regras/`).

Escopo lido: o diff inteiro `1e2ac345..6ac0e921` (5 arquivos: `docs/regras/R-SEGURANCA.md`, `agents/security-engineer.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `tests/test_achado_teto_doc.py`, o fragmento do changelog). `refs/pull/1020` = 6ac0e921.

Mérito do afrouxamento: autorizado pela decisão C do dono de 28/11 11:47 (gravada em `docs/pedidos/v0481.md`, linha 259), com a marca `[afrouxa-regra: R-SEGURANCA ...]` no título do PR. O texto novo segue a decisão: só o recomendado que o próprio revisor marca `não explorável` vira cartão quando não há outra volta; o explorável e o bloqueante com `explorável: S<n>` continuam voltando, e `RecomendadoNaoExploravel.test_so_o_revisor_marca_e_o_exploravel_segue_voltando` cobre isso. As invariantes de `tests/config.json` para `R-SEGURANCA.md` seguem presentes. Tirar a linha `Propósito:` tem precedente (`R-QA.md` já não a tem) e não enfraquece nenhum controle.

O que reprova: o head deixa a suíte vermelha em duas guardas de tamanho, e as duas passam na base.

- ci: 6ac0e9211dfdc7bfc95d06b4f80bb4969583a071 vermelho (suíte parte 3/5 e parte 5/5; `bateria` vermelha por consequência)

## Achados
- A1 (bloqueante) docs/regras/R-SEGURANCA.md:15 · a frase nova passa do teto de texto da regra: `test_metricas_texto` falha no head (frase_max 53 > 46; frase_media_x10 195 > 176) e passa na base 1e2ac345; suíte 3/5 do CI vermelha. Retirar a linha Propósito não bastou para caber
- A2 (bloqueante) agents/security-engineer.md:17 · o agente passa do orçamento: `test_orcamento_instrucao` dá agente_caracteres 6788 > teto 6645 no head e passa na base; suíte 5/5 do CI vermelha. Corte ao menos 143 caracteres sem subir o teto
- A3 (recomendado) docs/security/_modelo.md:19 · não explorável: o modelo que o revisor copia ainda diz que o recomendado de segurança sempre volta e é corrigido antes do merge; diverge das três fontes que este PR alinha. Incluir a exceção do não explorável sem outra volta
- A4 (recomendado) docs/regras/R-SEGURANCA.md:15 · não explorável: a marca `não explorável` não tem forma literal na linha de `## Achados` nem conferência por máquina; quem decide o que fica de fora passa a ser a leitura do Jarvis. Fixar o prefixo do texto (ex.: `não explorável:`) e avisar no `brief gerar --volta`

## Sondas

## Detalhe dos achados
**A1.** Evidência: `python3 -m unittest tests.test_metricas_texto.MetricasDoTexto.test_nenhuma_metrica_passa_do_teto` no head falha com as duas métricas acima; com `docs/regras/R-SEGURANCA.md` e `agents/security-engineer.md` revertidos para a base 1e2ac345, passa (OK). Log do CI: job 141406616164. Caminho de ataque: não há; é defeito provado (guarda vermelha) num arquivo com gatilho (`docs/regras/`), e o PR não entra com a suíte vermelha. Severidade: baixa. Correção mínima: dividir a frase longa da linha 15 em frases curtas ou levar o detalhe da exceção para `skills/briefs-e-conferencia/autor-ate-o-merge.md` (que já o tem) e deixar na regra só o resumo; não subir o teto (a mensagem do teste o diz). Esforço: P. Dono: tech-lead (autor).

**A2.** Evidência: `python3 -m unittest tests.test_orcamento_instrucao.Orcamento.test_nenhum_agente_passa_do_teto` no head dá `security-engineer: agente_caracteres = 6788 passa do teto 6645`; na base, OK. Log do CI: job 141406616065. Caminho de ataque: não há; defeito provado. Severidade: baixa. Correção mínima: encurtar a cláusula nova da linha 17 (por exemplo, citar só o ID: "salvo o seu `não explorável`, que sem outra volta vira cartão (`R-SEGURANCA`)") ou cortar outro trecho do mesmo item, e ajustar a frase em `NAO_EXPLORAVEL` de `tests/test_achado_teto_doc.py`. Esforço: P. Dono: tech-lead (autor).

**A3.** Evidência: `docs/security/_modelo.md:19` ("na segurança, volta ao autor e é corrigido antes do merge", sem exceção). Caminho de ataque: nenhum; o efeito é o revisor seguir o modelo e não marcar o achado, de modo que a exceção nunca é usada (o lado seguro). Severidade: informativa. Correção mínima: acrescentar a exceção, citando `R-SEGURANCA`. O item E13.39 do Histórico, que cobriria o modelo, não está nas Etapas do pedido. Esforço: P. Dono: tech-lead.

**A4.** Evidência: `bin/forge-check:4572` só reconhece `explorável: S<n>`; não há nada que leia `não explorável`. Caminho de ataque: nenhum externo; o risco é o orquestrador deixar fora da volta um recomendado que o revisor não marcou. O impacto fica limitado a um recomendado (por definição, sem ataque provado) virar cartão. Severidade: baixa. Correção mínima: a linha do achado leva o texto começando por `não explorável:` (o que este parecer já faz em A3 e A4); o `brief gerar --volta` avisa quando um recomendado de segurança sem essa marca fica fora do `--incluir`. Esforço: M. Dono: tech-lead.

Pela regra nova, A3 e A4 entram na volta que A1 e A2 já abrem.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e os testes acima, rodados localmente. Faltaram no ambiente: gitleaks, semgrep, zizmor, actionlint e osv-scanner. Para um diff só de texto e teste, a falta não muda o resultado; fica registrada como lacuna.
