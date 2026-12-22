---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-fim-frontmatter
commit: dc13ec0bfbe2afa819221b2525f9481ee33048d3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1660, commit: no corpo do parecer, E1.3376)

Diff lido inteiro (`11c37902...dc13ec0b`): um teste em `tests/test_fechar_pareceres_release.py:106`, a spec `tests/mutantes/v049-teste-fim-frontmatter.json` e o fragmento do changelog. Nada em `bin/`, `hooks/`, workflow nem `tests/config.json`; nenhum teste existente mudou.

- ci: dc13ec0bfbe2afa819221b2525f9481ee33048d3 verde

CI do head: suíte 1 a 10, bateria, instalação, mutação, teto de pulados e catraca em pass; pendente só `bateria (espera parecer)`.

O que foi conferido:
- **Não afrouxa a leitura.** `commits_dos_pareceres` (`bin/forge-fechar:878-884`) está intacta: exige `---` na primeira linha, para no segundo `---` e só aceita sha de 40 caracteres. O teste novo prende a parada, que nenhum teste cobria.
- **O sha do corpo não é buscado.** O teste cobra três coisas: o sha do frontmatter chega, o do corpo não existe na cópia e nenhuma busca cita `refs/pull/6/head`. O sha do corpo é filho do outro, então buscar o legítimo não o traz, e a ausência dele prova o que diz.
- **O teste não passa por vazio.** O mutante que tira a parada (`bin/forge-fechar:881`) morreu no job de mutação do CI neste head.
- **Não esconde parecer forjado.** A função só decide quais objetos buscar por leitura, nos dois usos (`bin/forge-fechar:1913` e `:2568`); não dá veredito. O teste não cria exceção, máscara nem pulo, e o parecer forjado segue barrado por quem o julga (`bin/forge-fechar:2675`), que o PR não toca.

Teste rodado aqui: o módulo `tests/test_fechar_pareceres_release.py`, 8 testes OK. O `bin/forge-mutante` local recusou pela carga da máquina e nada executou; vale a prova do CI.

## Gatilhos
Gatilhos: teste de controle do Forge (leitura do parecer no fechamento)

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código tocado, o módulo de teste e o log do job de mutação. Faltam no PATH gitleaks e semgrep (lacuna); o diff não traz segredo, dependência nem workflow.
