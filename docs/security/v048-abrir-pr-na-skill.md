---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-na-skill
commit: 9b4db9fe1fa7b156c5427ea9f97995c0b43d93f2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1094, revalidação da volta 1, E14.1086)

Gatilhos: controle da fábrica (texto normativo de skill do Jarvis, R-SEGURANCA), invariante em tests/config.json.

Delta lido: `forge-check parecer delta` de 085cbf0e..a52850e3; no domínio, skills/briefs-e-conferencia/SKILL.md e tests/config.json (o resto do intervalo são pareceres de review e QA, changelog.d e tests/test_forge.py, este lido só pela sonda S1). A 1ª rodada fica no git.

## Resumo
- **A1 (bloqueante): resolvido.** O apontador saiu do passo 2 de "Antes de delegar" (texto do brief) e foi para "Ao receber a entrega" nomeando quem o roda: "o `tech-lead` o abre após o push" (skills/briefs-e-conferencia/SKILL.md:22), coerente com `pr_criar: ["tech-lead"]` (hooks/conformidade.json:24). O texto do Jarvis não manda mais o Jarvis rodar o que só o tech-lead pode. O invariante (tests/config.json:280) segue a frase nova, com `--titulo`.
- **Sonda S1:** o literal da 1ª rodada está, idêntico e num literal só, em tests/test_forge.py:8550 (`SONDA_SEGURANCA`); o teste `test_sonda_da_seguranca_quem_roda_e_o_tech_lead` (tests/test_forge.py:8585) prova a política e que o apontador não volta ao texto do brief. Rodei `python3 -m unittest tests.test_forge.AbrirPrApontadoNaSkill`: 4 testes, OK.
- **Nada afrouxou no resto do delta:** as compactações ("ou o selo reprova", "confere o estado", "Divergência do `Provas:`", "Vai ao autor", e "Cite a receita de `envio-de-parecer.md`" sem o parêntese) só reescrevem; o conteúdo segue na receita citada e nas regras R-BRIEF, R-PROVA e R-REVIEW.
- A recomendação da 1ª rodada (o hook barrar o `forge-abrir-pr` do jarvis) segue em ideias pela ordem do dono em vigor; não é achado deste PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, git e unittest local da classe da sonda. Sem dependência, segredo nem workflow no delta.

CI no Revisar-sha: run 46615532489 (CI) e 46615532487 (Catraca) em success; os commits depois dele (84b18804, a52850e3) são só pareceres.

- ci: 9b4db9fe1fa7b156c5427ea9f97995c0b43d93f2 verde
