---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-quem-grava-texto
commit: add4c2d636a517c1e8e16fb4fec17cdef3683dca
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (PR 1539, corte C15, quem grava e envia o parecer, E1.2419)

Base `8027294d5ac2`, diff de 2 commits (6426b3fc, add4c2d6): `agents/qa-engineer.md`, `agents/security-engineer.md`, teste, spec de mutantes e fragmento de changelog. Pergunta da etapa: a regra nova e o texto encurtado afrouxam algum controle dos agentes de portão? Resposta: não.

## Gatilhos
Gatilhos: controles do Forge (texto dos agentes de portão)

## O que foi lido
- Regra nova (`agents/qa-engineer.md:20`, `agents/security-engineer.md:17`): desempata brief × delegação a favor do brief, que é selado (sha256) e conferido por `forge-check brief`; a delegação é texto livre sem selo. Preferir o artefato selado aperta, não afrouxa. O escopo é só o envio do parecer: a linha fica logo abaixo de "Commite o parecer na branch revisada", cujos limites seguem intactos (só o arquivo do parecer, só em `docs/security/`, nunca `docs/security/aceites/`, nem código); e quem barra a escrita fora da pasta é o hook `conformidade`, não o texto. Sem o campo, vale o envio escrito no brief; sem os dois, o conflito vai ao relatório "sem adivinhar": nenhum caminho deixa o agente escolher a instrução mais frouxa. Nenhuma via contorna `R-VERIFY` (pull --rebase, sem `--force`).
- Campo `Parecer:` do brief: não existe ainda no gerador (`bin/forge-check` só usa `Parecer:` como linha do merge, M15.1); o 1.º ramo da regra fica dormente até o C11, como a E1.2405 declara (interino). Hoje vale o 2.º ramo, o envio escrito no brief.
- Texto encurtado do `security-engineer`, frase a frase contra a base: invariantes de `tests/config.json` todos presentes (CI verde); o "revisa o pipeline e a infra" que saiu do item 4 segue no item 2 e nos Limites; "requisitos de segurança"/"review de segurança" → "requisitos"/"review" no parágrafo que abre com "postura de segurança", sem perda; item 5 sem mudança de sentido. Única perda: A1.
- Texto encurtado do `qa-engineer`, pelo lado da segurança: casos de abuso com `R-SEGURANCA`, "Não declara seguro", proibição de `skip`, oráculo EXT-1 e `R-CONFORMIDADE` mantidos. O A1 do review (contrato da API) muda o alcance da automação para mais, não afrouxa controle; fica com o review.

## Achados
- A1 (recomendado) agents/security-engineer.md:18 · não explorável: "o diff do seu domínio desde o parecer" perdeu "desde o parecer"; a âncora do delta fica só no comando, que a define. Lido como diff desde a base, é mais amplo, não mais frouxo. Cartão; voltar o termo quando houver margem no orçamento.

## Sondas

## Detalhe dos achados
A1 · evidência `agents/security-engineer.md:18` (base: "(o diff do seu domínio desde o parecer)") · caminho de ataque: nenhum; quem calcula o delta é `forge-check parecer delta`, e a leitura errada possível do texto relê mais, não menos · severidade: informativa · correção mínima: voltar "desde o parecer" (17 caracteres; o arquivo está a 1 do teto do orçamento, então cortar em outra frase) · esforço P · dono: autor do PR (tech-lead da E1.2405).

## Provas
- CI do Revisar-sha (run 49651889121, headSha add4c2d6): todos os jobs `success` (bateria, suíte 10/10, instalação, mutação das specs do diff de `tests/mutantes/v049-parecer-quem-grava-texto.json`), só os de push na develop pulados.
- Rodado aqui no add4c2d6: `python3 -E -s -m unittest tests.test_parecer_quem_grava_texto`, 2 testes, OK. Os mutantes da spec, pelo CI (a máquina recusou por carga).
- ci: add4c2d636a517c1e8e16fb4fec17cdef3683dca verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Só leitura de texto e do diff; varreduras de segredo e de dependência não se aplicam (sem dependência nem segredo no diff).
