---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: e22da1dc2fae24d38e02232f899855df1af715d4
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1162, espera do pesado pelo relógio), reemissão

Reemissão do parecer de 8a79e2c3 no mesmo head (e22da1dc), pela ordem do dono de 03/12: trava que lê grafia de comando vai a ideias; a proteção real é o ambiente ou o GitHub. E1.64. Delta lido: `forge-check parecer delta` em `e22da1dc..bff454af`: nenhum arquivo do domínio mudou (só os pareceres de review, QA e segurança). A rodada anterior está no git (8a79e2c3).

**Afrouxa: não.** Gatilhos: hook de controle (hooks/pesado.py, R-TETO), analisador de comando.

## Estado dos achados anteriores
- A1 a A6 fechados (como em 8a79e2c3). Nada fora de grafia de comando ficou aberto do lado da segurança.
- A7, A8 e A9 seguem provados (S8 a S10 de 8a79e2c3) e são grafia de comando no semáforo do teste pesado: `-` sozinho depois do `-c` da casca, opção curta junta do python que leva argumento, interpretador por caminho. Os três são formas de escrever o mesmo comando que o analisador não reconhece; nenhum toca segredo, permissão ou dado. Pela ordem do dono saem do portão e ficam como ideia (I-PESADO-GRAFIA-A7-A9 em `docs/kanban/ideias.md`); a proteção real seria o próprio mutante e a suíte dirigida tomarem a vez no ambiente, não o hook lendo o texto.

## Achados
- A7 (recomendado) hooks/pesado.py:342 · ideia I-PESADO-GRAFIA-A7-A9 (ordem do dono 03/12, grafia de comando, não segura o merge): `bash -c - "bin/forge-mutante x.json"` não pesa (S8 de 8a79e2c3)
- A8 (recomendado) hooks/pesado.py:363 · ideia I-PESADO-GRAFIA-A7-A9 (ordem do dono 03/12, grafia de comando, não segura o merge): python com curta junta terminada em W ou X (`-bW ignore`, `-IX dev`) não pesa (S9 de 8a79e2c3)
- A9 (recomendado) hooks/pesado.py:366 · ideia I-PESADO-GRAFIA-A7-A9 (ordem do dono 03/12, grafia de comando, não segura o merge): `/bin/bash -c "bin/forge-mutante x.json"` não pesa (S10 de 8a79e2c3)
- A10 (bloqueante) hooks/pesado.py:338 · CI do head revisado vermelho: `catraca (conferência)` falha por R-QA, guardas de hooks/pesado.py mudadas sem mutante declarado (linhas 338, 340, 343 e 345 da texto_do_c). Dono: autor; declarar os mutantes na spec do item

## Detalhe
A10 não é grafia de comando nem segurança nova: é o portão do CI, sem o qual o parecer não aprova (PQ-3 do brief). A catraca (job 144722057499 do head e22da1dc) diz "guarda de hooks/pesado.py mudada sem mutante declarado" para `j < len(palavras)`, `p == '--'`, `c` e `p.startswith('--')`. Correção mínima: a spec do item (tests/mutantes/v049-pesado-espera-relogio.json ou a -2) passa a cobrir essas quatro guardas, num head novo com o CI todo verde. Com isso e sem outra mudança no domínio, o parecer vira aprovado na volta. Esforço P.

## Riscos aceitos e ferramentas
Nenhum risco aceito (A7 a A9 vão a ideias por ordem do dono, não por aceite de risco).
- ci: head e22da1dc com checks concluídos; tudo verde (bateria, suíte 10/10, instalação python 3.14, teto de pulados) menos `catraca` e `catraca (conferência)`, vermelhos (A10). O head atual do PR (bff454af, só pareceres) não tem checks.

A suíte e o mutante não rodaram nesta máquina (trabalho leve; o parecer reprova pelo CI). Ferramentas: leitura do delta e dos logs do CI.
