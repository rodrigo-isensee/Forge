---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-jarvis-md
commit: 9bd5888fbaecef1e6ebdc982929ab59e2205eee3
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.346, PR 1010, 1ª rodada)

Escopo: diff `31ddb406..9bd5888f` (4 arquivos: `agents/jarvis.md` passo 6, `tests/test_jarvis_nucleo.py`, `docs/melhoria/faixa-jarvis-md.md`, fragmento de changelog). Origem: DECISÃO DO DONO 2026-11-28 11:47, item C (`docs/pedidos/v0481.md:259`).

- ci: 9bd5888fbaecef1e6ebdc982929ab59e2205eee3 vermelho (run 46255398937, suíte parte 3/5: test_forge.AntiDuplicacao.test_regra_so_na_fonte acusa texto de R-SEGURANCA copiado em docs/melhoria/faixa-jarvis-md.md:12; defeito fora do domínio de segurança, para o autor corrigir citando o ID)

## Gatilhos
Gatilhos: controles do Forge (regra de volta do recomendado de segurança no núcleo do Jarvis, arquivo protegido pelo rótulo do dono).

## Achados
- A1 (bloqueante) agents/jarvis.md:31 · "o não explorável sem outra volta vira cartão" não diz quem declara não explorável; a decisão C pede o que o próprio revisor diz não ser explorável. Sem isso, o Jarvis pode classificar sozinho e mandar a cartão um recomendado explorável. Correção: "o não explorável pelo revisor"; teste junto.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `agents/jarvis.md:31` ("o de segurança volta (o não explorável sem outra volta vira cartão)") e `tests/test_jarvis_nucleo.py:166-168`, que trava exatamente essa frase; a decisão de origem (`docs/pedidos/v0481.md:259`) diz "Recomendação de segurança que o próprio revisor diz não ser explorável", e o Objetivo do brief E14.346 repete "só o não explorável, dito pelo próprio revisor, vira cartão". Caminho: o parecer de segurança traz um recomendado com caminho de ataque (sem a sonda de bloqueante); a volta não existe por outro motivo; o Jarvis, lendo só o núcleo, julga ele mesmo que não é explorável e o converte em cartão; o item segue ao merge com o defeito, e o juízo de explorabilidade sai do papel de segurança (`R-SEGURANCA`: "o QA e o tech-lead não declaram seguro", e o Jarvis também não). Severidade: média (afrouxa, além do decidido pelo dono, a regra que segura o recomendado de segurança em todos os projetos). Correção mínima: no passo 6, "(o não explorável pelo revisor sem outra volta vira cartão)" (13 caracteres a mais; o núcleo mede 37495 de 37511, cabe) e o `assertIn` de `test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona` com a mesma frase. Esforço: P. Dono: autor do E14.342.

Conferido sem achado: a retirada de "os três portões numa volta única" do passo 6 não perde o controle, porque o próprio passo 6 mantém "O bloqueante, com evidência, volta num brief único ao autor" e a frase segue em `agents/tech-lead.md:20` com invariante em `tests/config.json:379` e `:948`. Os textos de outras faixas que seguem com a regra antiga (`docs/regras/R-SEGURANCA.md:17`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `agents/security-engineer.md`, os `_modelo.md`) são mais restritivos que o novo, logo a divergência temporária não abre caminho; está declarada em `docs/melhoria/faixa-jarvis-md.md` e fica com o E13.39. Rodei `tests.test_jarvis_nucleo` no head: 46 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff; sem código executável novo, sem varredura de segredo ou dependência aplicável.
