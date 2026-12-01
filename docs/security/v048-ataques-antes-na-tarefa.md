---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ataques-antes-na-tarefa
commit: 79b9616ec1a0f11955fa301d5221b865c0b4d151
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1089, E14.967)

Escopo: o diff `8ed2ca2a..79b9616e` (skills/briefs-e-conferencia/SKILL.md, tests/config.json, tests/mutantes/checagem-do-brief.json, changelog.d/v048-ataques-antes-na-tarefa.md).

- ci: 79b9616ec1a0f11955fa301d5221b865c0b4d151 verde

## Gatilhos
Gatilhos: controles do Forge (tests/config.json)

## Achados
- A1 (bloqueante) skills/briefs-e-conferencia/SKILL.md:12 · Regra nova inexequível: manda a security-engineer escrever no brief, mas hooks/conformidade.json:69-71 dá docs/briefs/ só ao jarvis (S1); tests/config.json:278 congela o texto. Correção: a segurança entrega as linhas e o Jarvis as põe no brief antes do selo; ajustar o invariante.

## Sondas
- S1 · fixture tests/hooks/conformidade/brief-contrib-tech-lead-bloqueia.json com agent_type forge:security-engineer (Write e Edit num brief de outro pedido na raiz de contribuição) · espera: escrita aceita, como a regra nova pede · obtido: codigo=2, recusa do hook conformidade (brief é do jarvis)

## Detalhe dos achados
**A1.** Evidência: skills/briefs-e-conferencia/SKILL.md:12 ("antes, a `security-engineer` escreve no brief") contra hooks/conformidade.json:69-71 (docs/briefs/, ~/.forge-contrib/docs/briefs/ e ~/.forge-contrib/*/docs/briefs/, todos só do papel jarvis). A sonda S1 roda a fixture do hook pelo próprio corpus (`test_hooks.Fixture` e `rodar`), trocando só o agent_type; com forge:jarvis a mesma entrada passa (codigo=0). Caminho: não é ataque, é defeito de comportamento provado num controle do Forge; quem segue a skill é barrado pelo hook, e a saída mais curta (o Jarvis selar sem as linhas) esvazia a regra sem que nada acuse. O invariante novo em tests/config.json:278 prende justamente a frase inexequível. Severidade: baixa (sem perda de segurança imediata; a regra nova fica sem efeito). Correção mínima: texto do tipo "a `security-engineer` entrega os ataques que vai testar, até 3 linhas, e o Jarvis os põe no brief antes do selo", com o trecho do invariante trocado junto. Esforço: P. Dono: autor da branch.

Exequível no resto: a ordem (linhas antes do selo, passo 3) é compatível com o `forge-check brief selar`, já que o brief editado pede selo novo (SKILL.md:14). A regra não substitui o parecer final: o texto diz "ataques que vai testar" e o portão segue em R-SEGURANCA e R-REVIEW, que o PR não toca.

Compactação (SKILL.md:1-27): li cada linha alterada; nenhuma regra afrouxou. O "numa passada" saiu da linha dos portões (SKILL.md:21), mas segue no título e no texto de R-REVIEW (docs/regras/R-REVIEW.md:3); "dúvida de conteúdo" virou "dúvida" no conferente, que é só leitura (hooks/conformidade.json:17); "em todo tipo que escreve" virou "em agente que escreve", mesmo alcance do hook `agentes`. Os invariantes da skill em tests/config.json seguem casando (CI verde) e a guarda de tests/mutantes/checagem-do-brief.json:41 casa o texto novo (ChecagemDoBrief: 7 testes OK, rodados à mão). Estilo, para o tech-lead: "Compare-a ao `Provas:`" (SKILL.md:20) tem antecedente ambíguo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, a sonda S1 pelo corpus de fixtures do hook e `gh pr checks`/`gh run list` para o CI; varredura de segredo não se aplica (só texto de processo).
