---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-agentes-parecer-envio-unico
commit: 46cd36696a36c8eaff88e8c71c134f423ad8c2d0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-25
---
# QA: v052, agentes param no commit do parecer (E900.287, PR 1783)

- ci: 46cd36696a36c8eaff88e8c71c134f423ad8c2d0 verde

Run 51858136321: `gh pr checks 1783` todo verde (10 partes da suíte, instalação, teto de pulados, catraca, mutação das specs do diff), fora `bateria (espera parecer)`, pendente, e os pulados de push na develop.

afrouxamento real: não. Sai a ordem de o revisor enviar; a publicação antes do commit e o commit só do parecer seguem nos quatro textos. No `qa-engineer`, "sem mutante é achado seu" vira "sem mutante é achado" (teto de caracteres); a obrigação continua na skill `qa-testing`.

## Achados

- A1 (recomendado) agents/security-engineer.md:16 · o texto admite commit com parecer e modelo de ameaças e manda parar nele; o `forge-enviar-pareceres` recusa commit com dois arquivos (sonda em brinquedo), e a rodada cai no envio um por vez da receita.
- A2 (recomendado) tests/test_agentes_envio_de_parecer.py:9 · o teste só barra as formas do verbo "enviar"; com "faça `git push` do parecer" ou "faça o envio" ao lado da parada no commit, segue verde (sonda).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os quatro agentes mandam parar no commit e relatar a cópia | `tests/test_agentes_envio_de_parecer.py`, um por agente | cada uma das quatro frases | passou (4/4) |
| Textos dos agentes que mandam o revisor enviar: de 4 para 0 | o mesmo, linhas com "parecer" | verbo "enviar" ao lado da parada | passou; limite em A2 |
| Um comportamento, até 150 linhas | `git diff --stat` contra a base | 150 | 118 linhas, 7 arquivos |
| Não afrouxa | leitura do diff | n/a | confirmado |

## Cenários e resultado real

**Quem segue só o texto do agente e a receita chega ao parecer publicado sem reiniciar o CI a cada um?** Sim no caso de um documento por cópia: publica, commita só o parecer, para e relata a cópia; a receita manda quem fecha a rodada juntar e enviar uma vez. A exceção é A1. O envio único foi conferido por leitura do script e sonda da conferência do commit, não por uma rodada real com PR.

**Os mutantes declarados cobrem as quatro frases?** Sim. `tests/mutantes/v052-agentes-parecer-envio-unico.json` devolve "e envie" a cada um dos quatro agentes, um por frase, e traz mais três guardas (envio ao lado da parada, parada removida, caminho da receita). `--cobertura --base b1176a7f22579c7e301151220ad962e7377037e6` não lista condição descoberta.

Mutantes à mão: não rodados aqui. `bin/forge-mutante` recusou duas vezes ("CPU estrangulada no cgroup. Nada foi executado"). Vale o check `mutação (specs do diff)` verde no run 51858136321, sobre o mesmo head.

Teste do diff: `python3 -m unittest tests.test_agentes_envio_de_parecer`, 4 testes, OK.

Vermelho antes do verde:

```
vermelho: base=b1176a7f2257 head=46cd36696a36 módulos=test_agentes_envio_de_parecer (restrito por --modulos)
revertidos à base: agents/devops-engineer.md, agents/qa-engineer.md, agents/security-engineer.md, agents/tech-lead.md, changelog.d/v052-agentes-parecer-envio-unico.md
mantidos no HEAD: tests/mutantes/v052-agentes-parecer-envio-unico.json, tests/test_agentes_envio_de_parecer.py
tests.test_agentes_envio_de_parecer.EnvioDeParecer.test_devops_engineer_para_no_commit · H=ok · B=falha · prova (asserção)
tests.test_agentes_envio_de_parecer.EnvioDeParecer.test_qa_engineer_para_no_commit · H=ok · B=falha · prova (asserção)
tests.test_agentes_envio_de_parecer.EnvioDeParecer.test_security_engineer_para_no_commit · H=ok · B=falha · prova (asserção)
tests.test_agentes_envio_de_parecer.EnvioDeParecer.test_tech_lead_para_no_commit · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=4
```

Permissões, acessibilidade e falha de API: não se aplicam (só texto de agente e teste).
